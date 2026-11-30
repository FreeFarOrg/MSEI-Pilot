"""Rule-based DOSA owner exception cards. No developer scoring and no action execution."""
import hashlib,json
def _hash(value):
 return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
def _card(event,rule,severity,title,summary):
 return {"alert_id":"DOSA-"+_hash({"event_id":event["event_id"],"rule_id":rule})[:20].upper(),"rule_id":rule,"severity":severity,
 "title":title,"summary":summary,"event_id":event["event_id"],
 "evidence":{"source":event["source"],"observed_at":event["observed_at"],"collection":event["collection"],"resource_id":event["resource_id"],
 "before":event["before"],"after":event["after"],"previous_snapshot_id":event["previous_snapshot_id"],"current_snapshot_id":event["current_snapshot_id"]},
 "decision_required":True,"owner_options":[{"id":"acknowledge","label":"مشاهده و ثبت اطلاع"},{"id":"investigate","label":"درخواست بررسی تکمیلی"},
 {"id":"defer","label":"تعویق تصمیم"},{"id":"request_human_review","label":"ارجاع به بازبین انسانی"},{"id":"dismiss_with_reason","label":"رد هشدار با ذکر دلیل"}],
 "execution_authority":"none"}
def classify_event(event,default_branch):
 c=event["collection"]; after=event.get("after") or {}; before=event.get("before") or {}
 if c=="branches":
  if after.get("name")==default_branch and after.get("protected") is False:
   return _card(event,"DEFAULT_BRANCH_UNPROTECTED","critical","شاخه پیش‌فرض بدون حفاظت","شاخه پیش‌فرض در Snapshot فعلی محافظت‌شده گزارش نشده است؛ قواعد حفاظت باید دستی بررسی شوند.")
  if before.get("protected") is True and after.get("protected") is False:
   return _card(event,"BRANCH_PROTECTION_REMOVED","critical","حفاظت شاخه حذف شده","وضعیت حفاظت شاخه از فعال به غیرفعال تغییر کرده است.")
 if c=="workflow_runs" and after.get("status")=="completed" and after.get("conclusion") in {"failure","timed_out","action_required"}:
  return _card(event,"WORKFLOW_FAILED","high","اجرای گردش‌کار ناموفق","یک اجرای GitHub Actions ناموفق تکمیل شده است؛ علت و دامنه اثر نیازمند بررسی است.")
 if c=="pull_requests":
  if event["event_type"]=="added" and after.get("state")=="open" and after.get("draft") is False:
   return _card(event,"PR_READY_FOR_REVIEW","medium","درخواست ادغام آماده بازبینی","یک Pull Request غیر Draft ایجاد شده و نیازمند تخصیص بازبین است.")
  if before.get("draft") is True and after.get("draft") is False and after.get("state")=="open":
   return _card(event,"PR_MARKED_READY","medium","درخواست ادغام از Draft خارج شد","وضعیت PR به آماده بازبینی تغییر کرده است.")
  if before.get("base") and after.get("base") and before.get("base")!=after.get("base"):
   return _card(event,"PR_BASE_CHANGED","high","شاخه مقصد PR تغییر کرد","شاخه مقصد Pull Request تغییر کرده و باید با سیاست مخزن تطبیق داده شود.")
 return None
def build_owner_report(snapshot,comparison):
 alerts=[card for event in comparison.get("events",[]) if (card:=classify_event(event,snapshot["repository"].get("default_branch")))]
 order={"critical":0,"high":1,"medium":2,"low":3}; alerts.sort(key=lambda x:(order.get(x["severity"],9),x["alert_id"]))
 counts={level:sum(1 for a in alerts if a["severity"]==level) for level in ("critical","high","medium","low")}
 return {"schema_version":"0.2.0","repository":snapshot["repository"]["full_name"],"generated_at":snapshot["captured_at"],
 "snapshot_id":snapshot["snapshot_id"],"comparison_status":comparison["status"],"coverage_warnings":comparison.get("coverage_warnings",[]),
 "alert_count":len(alerts),"severity_counts":counts,"owner_attention_required":any(a["severity"] in {"critical","high"} for a in alerts),
 "alerts":alerts,"policy":{"no_developer_performance_scoring":True,"no_automatic_actions":True,"silence_is_not_consent":True,"human_owner_retains_decision_authority":True}}
