# inews_client.py
import xml.etree.ElementTree as ET
from connect_utils import inews_session, MAX_BATCH
from safe_soap import safe_call, SoapEmptyBody

def _parse_story(nsml: str):
    """
    Given a StoryAsNSML XML blob, extract title, body, and video-id fields.
    """
    root   = ET.fromstring(nsml)
    fields = root.find("fields")
    # title
    title_el = fields.find("string[@id='title']") if fields is not None else None
    title    = title_el.text.strip() if title_el is not None else "<no title>"

    # body
    body_el = fields.find("text[@id='body']") if fields is not None else None
    body    = body_el.text.strip() if body_el is not None else "<no body>"

    # video-ID (XML id="video-id")
    video_el = fields.find("string[@id='video-id']") if fields is not None else None
    video_id = video_el.text.strip() if video_el is not None else "<no video-id>"

    return {
        "title":    title,
        "body":     body,
        "video_id": video_id
    }

def get_stories(queue_name: str):
    """
    Fetch every story in the given rundown queue, returning a list of dicts:
    { title, body, video_id }.
    """
    results = []
    # open + close session automatically
    with inews_session() as (system_client, q_client):
        # point at the rundown
        try:
            safe_call(
                q_client.service.SetCurrentQueue, "SetCurrentQueue",
                QueueFullName=queue_name
            )
        except SoapEmptyBody:
            pass

        nav_enum = q_client.get_type('ns1:GetStoriesNavigationEnum')
        all_stories = []

        # first batch, include body
        resp = safe_call(
            q_client.service.GetStories, "GetStories",
            Navigation=nav_enum('SAME'),
            NumberOfStoriesToGet=MAX_BATCH,
            IsStoryBodyIncluded=True
        )
        batch = getattr(resp, 'Stories', []) or []
        all_stories.extend(batch)

        # subsequent batches
        while len(batch) == MAX_BATCH:
            resp = safe_call(
                q_client.service.GetStories, "GetStories",
                Navigation=nav_enum('NEXT'),
                NumberOfStoriesToGet=MAX_BATCH,
                IsStoryBodyIncluded=True
            )
            batch = getattr(resp, 'Stories', []) or []
            all_stories.extend(batch)

        # parse each story
        for s in all_stories:
            nsml = getattr(s, 'StoryAsNSML', None)
            if nsml:
                results.append(_parse_story(nsml))
            else:
                # fallback if NSML not present
                results.append({
                    "title":    getattr(s, 'Slug', '<no title>'),
                    "body":     "<no body>",
                    "video_id": getattr(s, 'VideoID', '<no video-id>')
                })

    return results
