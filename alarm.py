"""다음 게시 시각이 가까우면 그때까지 기다렸다가 봇을 다시 실행한다 (2026-12-29 추가).

GitHub 예약 실행이 몇 시간씩 밀리거나 빠져서 제시간에 못 올리는 일을 막기 위한 것.
여기서는 게시하지 않는다. 시간이 되면 같은 워크플로를 수동 실행(workflow_dispatch)으로 깨우기만 하고,
실제 게시와 중복 확인은 지금처럼 post.py 가 한다.

- 게시 8시간 전부터 기다린다. 한 번에 최대 5시간(작업 한도 6시간), 남으면 다시 깨워 이어서 기다린다
- 5분마다 최신 일정(main 의 schedule.json, posted.json)을 다시 읽는다. 일정이 바뀌면 그대로 따라간다
- 이미 다른 실행이 기다리고 있으면 바로 끝낸다
- 워크플로를 꺼 두면(Disable) 깨우기가 거절되므로 게시되지 않는다
- 게시가 실패했으면 20분 뒤 다시 깨운다. 3번까지만 하고, 그 뒤는 예약 실행에 맡긴다
"""
import json, os, subprocess, sys, time, urllib.error, urllib.request
from datetime import datetime, timedelta, timezone

KST = timezone(timedelta(hours=9))
WINDOW = timedelta(hours=8)
MAX_WAIT = timedelta(hours=5)
STEP = 300
RETRY_AFTER = 20 * 60
RETRY_MAX = 3
WORKFLOW = "post.yml"
JOB_NAME = "다음 게시까지 기다리기"


def now():
    return datetime.now(KST)


def api(method, path, body=None):
    req = urllib.request.Request(
        f"https://api.github.com/repos/{os.environ['GITHUB_REPOSITORY']}/{path}",
        data=json.dumps(body).encode() if body is not None else None, method=method,
        headers={"Authorization": f"Bearer {os.environ['GH_TOKEN']}",
                 "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        raw = r.read()
        return json.loads(raw) if raw else {}


def latest():
    """main 의 최신 일정과 게시 기록. 못 읽으면 None (다음 차례에 다시 시도)"""
    try:
        subprocess.run(["git", "fetch", "-q", "--depth=1", "origin", "main"], check=True, timeout=60)
        show = lambda f: json.loads(subprocess.run(["git", "show", f"FETCH_HEAD:{f}"],
                                                   check=True, capture_output=True, timeout=30).stdout)
        return show("schedule.json"), show("posted.json")
    except Exception as e:
        print("최신 일정 읽기 실패:", e)
        return None


def waiting_times(schedule, posted):
    """아직 안 올린 글들의 게시 시각 (인스타와 스레드 각각)"""
    out = []
    for p in schedule:
        if p.get("instagram", True) and p["id"] not in posted:
            out.append(datetime.fromisoformat(p["publish_at"]))
        if p.get("threads") and f"{p['id']}@threads" not in posted:
            out.append(datetime.fromisoformat(p["threads"].get("publish_at", p["publish_at"])))
    return out


def someone_else_waiting():
    """먼저 시작해서 기다리는 실행이 있는지"""
    me = int(os.environ["GITHUB_RUN_ID"])
    try:
        runs = api("GET", f"actions/workflows/{WORKFLOW}/runs?status=in_progress&per_page=20").get("workflow_runs", [])
        for r in runs:
            if r["id"] < me:
                for j in api("GET", f"actions/runs/{r['id']}/jobs").get("jobs", []):
                    if j["name"] == JOB_NAME and j["status"] == "in_progress":
                        return r["id"]
    except Exception as e:
        print("다른 실행 확인 실패(그대로 기다림):", e)
    return None


def wake(retry=0):
    for n in range(3):
        try:
            api("POST", f"actions/workflows/{WORKFLOW}/dispatches", {"ref": "main", "inputs": {"retry": str(retry)}})
            print(f"{now():%m/%d %H:%M} 봇을 깨웠음")
            return True
        except urllib.error.HTTPError as e:
            msg = e.read().decode()[:300]
            print(f"깨우기 실패 {e.code}: {msg}")
            if "disabled" in msg.lower():
                print("워크플로가 꺼져 있음 → 게시하지 않고 끝냄")
                return True
        except Exception as e:
            print("깨우기 실패:", e)
        time.sleep(20)
    return False


def retry_later():
    """게시가 실패한 실행 뒤에 불림: 20분 뒤에도 안 올라간 글이 있으면 다시 깨움"""
    n = int(os.environ.get("RETRY") or 0)
    if n >= RETRY_MAX:
        print(f"{RETRY_MAX}번 다시 시도했지만 실패 → 다음 예약 실행에 맡김")
        return 0
    print(f"게시 실패 → {RETRY_AFTER // 60}분 뒤 다시 시도 ({n + 1}/{RETRY_MAX})")
    time.sleep(RETRY_AFTER)
    data = latest()
    if data and not [x for x in waiting_times(*data) if x <= now()]:
        print("그사이 올라감 → 다시 시도하지 않음")
        return 0
    return 0 if wake(n + 1) else 1


def main():
    if os.environ.get("RETRY") == "test":   # 점검용: 게시 없이 깨우기가 되는지만 확인
        return 0 if wake() else 1
    if os.environ.get("POST_RESULT") == "failure":
        return retry_later()
    time.sleep(60)   # 이어서 기다리는 경우 앞 실행이 완전히 끝날 시간을 줌
    other = someone_else_waiting()
    if other:
        print(f"이미 기다리는 실행이 있음 ({other}) → 끝냄")
        return 0
    start, data = now(), None
    while True:
        data = latest() or data
        t = now()
        if data:
            ahead = [x for x in waiting_times(*data) if x > start]
            due = min(ahead) if ahead else None
            if due is None or due - t > WINDOW:
                print(f"{t:%m/%d %H:%M} {WINDOW.seconds // 3600}시간 안에 올릴 글 없음 (다음: {due:%m/%d %H:%M})" if due
                      else f"{t:%m/%d %H:%M} 예정된 글 없음")
                return 0
            if t >= due or t - start >= MAX_WAIT:
                print("게시 시각이 됨" if t >= due else "5시간을 채워 이어서 기다리기")
                return 0 if wake() else 1
            left = min((due - t).total_seconds(), (start + MAX_WAIT - t).total_seconds(), STEP)
        elif t - start >= timedelta(minutes=30):
            print("30분 동안 일정을 읽지 못함")
            return 1
        else:
            left = 60
        time.sleep(max(left, 1))


if __name__ == "__main__":
    sys.exit(main())
