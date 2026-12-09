"""schedule.json에서 게시 시간이 된 게시물을 인스타그램(캐러셀)과 스레드에 올린다.

환경 변수
  IG_TOKEN       인스타그램 로그인 API 장기 액세스 토큰 (GitHub Secret)
  IG_USER_ID     인스타 프로페셔널 계정 ID (GitHub Secret)
  THREADS_TOKEN  스레드 장기 액세스 토큰 (GitHub Secret, 없으면 스레드는 건너뜀)
  IMAGE_BASE     이미지 공개 URL 앞부분 (예: https://raw.githubusercontent.com/<user>/<repo>/main/cards/)
  DRY_RUN=1      실제 게시 없이 무엇을 올릴지만 출력
  CHECK=1        게시 없이 연결만 점검

스레드 글은 schedule.json 항목에 "threads" 를 넣으면 같이 올라간다.
  "threads": {"text": "500자 이내 글", "images": [1], "topic_tag": "필라테스 강사"}
  - images: 붙일 카드 번호(1부터). 생략하면 글만, 2장 이상이면 캐러셀
    (카드로 그린 게시물의 1번은 스레드용 표지 cards/r/<id>_th.jpg 를 씀)
  - topic_tag: 스레드 주제 태그 1개 (마침표·& 불가). 생략 가능
  - publish_at: 생략하면 인스타와 같은 시간
  스레드에만 올릴 글은 항목에 "instagram": false 를 넣는다 (caption·images 없어도 됨)
  - 올린 기록은 posted.json 에 "<id>@threads" 로 남는다
"""
import json, os, sys, time, urllib.parse, urllib.request
from datetime import datetime, timezone, timedelta

KST = timezone(timedelta(hours=9))
# 인스타 로그인 토큰(IG...)은 graph.instagram.com, 페이스북 쪽 토큰(EA...)은 graph.facebook.com
_HOST = "https://graph.instagram.com/" if os.environ.get("IG_TOKEN", "").startswith("IG") else "https://graph.facebook.com/"
API = _HOST + os.environ.get("GRAPH_VERSION", "v24.0")
TH_HOST = "https://graph.threads.net"
TH_API = TH_HOST + "/v1.0"
ROOT = os.path.dirname(os.path.abspath(__file__))
SCHEDULE = os.path.join(ROOT, "schedule.json")
POSTED = os.path.join(ROOT, "posted.json")


def _request(method, url, token, params):
    params = dict(params, access_token=token)
    data = urllib.parse.urlencode(params).encode()
    if method == "GET":
        req = urllib.request.Request(url + "?" + data.decode())
    else:
        req = urllib.request.Request(url, data=data, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        path = url.split("/", 3)[-1]
        raise RuntimeError(f"{method} {path} 실패: {e.code} {e.read().decode()[:500]}")


def call(method, path, **params):
    return _request(method, f"{API}/{path}", os.environ["IG_TOKEN"], params)


def th_call(method, path, **params):
    return _request(method, f"{TH_API}/{path}", os.environ["THREADS_TOKEN"], params)


def wait_ready(container_id):
    for _ in range(30):
        s = call("GET", container_id, fields="status_code").get("status_code")
        if s == "FINISHED":
            return
        if s in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"컨테이너 {container_id} 상태 {s}")
        time.sleep(5)
    raise RuntimeError(f"컨테이너 {container_id} 준비 시간 초과")


def th_wait_ready(container_id):
    for _ in range(30):
        r = th_call("GET", container_id, fields="status,error_message")
        s = r.get("status")
        if s == "FINISHED":
            return
        if s in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"스레드 컨테이너 {container_id} 상태 {s} {r.get('error_message', '')}")
        time.sleep(5)
    raise RuntimeError(f"스레드 컨테이너 {container_id} 준비 시간 초과")


def images_of(post):
    """images 가 없으면 render.py 가 만든 cards/r/<id>_NN.jpg 를 쓴다"""
    if post.get("images"):
        return post["images"]
    return [f"r/{post['id']}_{i:02d}.jpg" for i in range(1, len(post["slides"]) + 1)]


def url_of(base, img):
    """이미지 공개 URL. 파일 이름의 한글을 %인코딩해야 메타 서버가 내려받음 (12/8 07번 게시 실패 원인)"""
    return base + urllib.parse.quote(img)


def publish(post, user_id, base):
    children = []
    for img in images_of(post):
        c = call("POST", f"{user_id}/media", image_url=url_of(base, img), is_carousel_item="true")
        children.append(c["id"])
    for c in children:
        wait_ready(c)
    parent = call("POST", f"{user_id}/media", media_type="CAROUSEL",
                  children=",".join(children), caption=post["caption"])
    wait_ready(parent["id"])
    return call("POST", f"{user_id}/media_publish", creation_id=parent["id"])["id"]


def th_images(post):
    nums = post["threads"].get("images", [])
    if not nums:
        return []
    all_imgs = images_of(post)
    # 카드로 그린 게시물의 표지(1장)는 쪽수·"넘겨보기" 없는 스레드용 표지(_th)로 대신
    return [f"r/{post['id']}_th.jpg" if (n == 1 and post.get("slides")) else all_imgs[n - 1]
            for n in nums if 1 <= n <= len(all_imgs)]


def th_publish(post, base):
    th = post["threads"]
    text = th["text"]
    if len(text) > 500:
        raise RuntimeError(f"스레드 글이 500자를 넘음 ({len(text)}자)")
    imgs = th_images(post)
    extra = {"topic_tag": th["topic_tag"]} if th.get("topic_tag") else {}
    if not imgs:
        c = th_call("POST", "me/threads", media_type="TEXT", text=text, **extra)
    elif len(imgs) == 1:
        c = th_call("POST", "me/threads", media_type="IMAGE", image_url=url_of(base, imgs[0]), text=text, **extra)
    else:
        children = [th_call("POST", "me/threads", media_type="IMAGE", image_url=url_of(base, i),
                            is_carousel_item="true")["id"] for i in imgs]
        for ch in children:
            th_wait_ready(ch)
        c = th_call("POST", "me/threads", media_type="CAROUSEL", children=",".join(children), text=text, **extra)
    th_wait_ready(c["id"])
    return th_call("POST", "me/threads_publish", creation_id=c["id"])["id"]


def ig_already(uid, post):
    """최근 인스타 게시물 중 같은 캡션이 있으면 그 id (오류 응답인데 실제로는 올라간 경우 대비, 12/10)"""
    key = (post.get("caption") or "")[:40]
    try:
        data = call("GET", f"{uid}/media", fields="id,caption", limit="10").get("data", [])
    except Exception as e:
        print("인스타 최근 게시물 조회 실패:", e)
        return None
    return next((m["id"] for m in data if key and (m.get("caption") or "")[:40] == key), None)


def th_already(post):
    """최근 스레드 글 중 같은 글이 있으면 그 id"""
    key = post["threads"]["text"][:40]
    try:
        data = th_call("GET", "me/threads", fields="id,text", limit="10").get("data", [])
    except Exception as e:
        print("스레드 최근 글 조회 실패:", e)
        return None
    return next((m["id"] for m in data if (m.get("text") or "")[:40] == key), None)


def th_refresh():
    """장기 토큰은 60일 동안 안 쓰면 만료 → 게시할 때마다 연장 (실패해도 게시에는 영향 없음)"""
    try:
        _request("GET", f"{TH_HOST}/refresh_access_token", os.environ["THREADS_TOKEN"],
                 {"grant_type": "th_refresh_token"})
        print("스레드 토큰 연장: OK")
    except Exception as e:
        print("스레드 토큰 연장 실패(게시에는 영향 없음):", e)


def check():
    """게시하지 않고 연결만 확인"""
    if os.environ.get("IG_TOKEN"):
        uid = os.environ["IG_USER_ID"]
        me = call("GET", uid, fields="username")
        print("인스타 계정 확인:", me.get("username"))
        first = json.load(open(SCHEDULE, encoding="utf-8"))[0]
        c = call("POST", f"{uid}/media", image_url=url_of(os.environ["IMAGE_BASE"], images_of(first)[0]), is_carousel_item="true")
        wait_ready(c["id"])
        print("인스타 이미지 업로드 확인: OK (게시하지 않음)")
    if os.environ.get("THREADS_TOKEN"):
        me = th_call("GET", "me", fields="id,username")
        print("스레드 계정 확인:", me.get("username"))
        first = json.load(open(SCHEDULE, encoding="utf-8"))[0]
        c = th_call("POST", "me/threads", media_type="IMAGE",
                    image_url=url_of(os.environ["IMAGE_BASE"], images_of(first)[0]), text="연결 점검")
        th_wait_ready(c["id"])
        print("스레드 이미지 업로드 확인: OK (게시하지 않음)")
    else:
        print("THREADS_TOKEN 없음: 스레드 건너뜀")


def main():
    if os.environ.get("CHECK") == "1":
        return check()
    schedule = json.load(open(SCHEDULE, encoding="utf-8"))
    posted = json.load(open(POSTED, encoding="utf-8")) if os.path.exists(POSTED) else {}
    now = datetime.now(KST)
    dry = os.environ.get("DRY_RUN") == "1"
    base = os.environ.get("IMAGE_BASE", "")
    errors = []

    def save():
        json.dump(posted, open(POSTED, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

    # 1) 인스타그램: 한 번 실행에 1개만 (밀린 게 여러 개여도 몰아서 올리지 않음)
    due = [p for p in schedule
           if p.get("instagram", True) and p["id"] not in posted
           and datetime.fromisoformat(p["publish_at"]) <= now]
    if not due:
        print(f"{now:%m/%d %H:%M} 인스타: 올릴 게시물 없음")
    else:
        post = sorted(due, key=lambda p: p["publish_at"])[0]
        print(f"인스타 게시 대상: {post['id']} ({len(images_of(post))}장)")
        if dry:
            print(post["caption"])
        else:
            uid = os.environ["IG_USER_ID"]
            media_id = ig_already(uid, post)
            if media_id:
                print(f"인스타: {post['id']} 은 이미 올라가 있음 → 기록만 함 ({media_id})")
            else:
                try:
                    media_id = publish(post, uid, base)
                    print(f"인스타 게시 완료: {post['id']} → {media_id}")
                except Exception as e:
                    media_id = ig_already(uid, post)
                    if media_id:
                        print(f"인스타 오류 응답이었지만 실제로 올라감 → 기록 ({media_id}): {e}")
                    else:
                        errors.append(f"인스타 {post['id']}: {e}")
            if media_id:
                posted[post["id"]] = {"media_id": media_id, "posted_at": now.isoformat()}
                save()

    # 2) 스레드: "threads" 가 있는 항목만, 한 번 실행에 1개만
    if not os.environ.get("THREADS_TOKEN"):
        print("스레드: THREADS_TOKEN 없음, 건너뜀")
    else:
        th_due = [p for p in schedule
                  if p.get("threads") and f"{p['id']}@threads" not in posted
                  and datetime.fromisoformat(p["threads"].get("publish_at", p["publish_at"])) <= now]
        if not th_due:
            print(f"{now:%m/%d %H:%M} 스레드: 올릴 글 없음")
        else:
            post = sorted(th_due, key=lambda p: p["threads"].get("publish_at", p["publish_at"]))[0]
            print(f"스레드 게시 대상: {post['id']} (이미지 {len(th_images(post))}장)")
            if dry:
                print(post["threads"]["text"])
            else:
                media_id = th_already(post)
                if media_id:
                    print(f"스레드: {post['id']} 은 이미 올라가 있음 → 기록만 함 ({media_id})")
                else:
                    try:
                        media_id = th_publish(post, base)
                        print(f"스레드 게시 완료: {post['id']} → {media_id}")
                        th_refresh()
                    except Exception as e:
                        media_id = th_already(post)
                        if media_id:
                            print(f"스레드 오류 응답이었지만 실제로 올라감 → 기록 ({media_id}): {e}")
                        else:
                            errors.append(f"스레드 {post['id']}: {e}")
                if media_id:
                    posted[f"{post['id']}@threads"] = {"media_id": media_id, "posted_at": now.isoformat()}
                    save()

    if errors:
        raise RuntimeError(" / ".join(errors))


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print("오류:", e)
        sys.exit(1)
