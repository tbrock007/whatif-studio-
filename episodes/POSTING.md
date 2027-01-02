# Posting One Problem History (set up Jan 1 2027)

- Instagram and TikTok @oneproblemhistory are linked in vidIQ and scheduled there, free. Leave Spawn keeps TikTok and Instagram on Buffer and YouTube on vidIQ. Never mix the two.
- YouTube runs through Zernio from Jan 8 2027 on (free, 2 accounts, unlimited posts). Account 6b381de88e2e3e0afe0c5a62, channel UCSwg5YMc2T4Iuf3Htlgd26w. `create_post` with the Buffer storage link, scheduledFor plus timezone America/Denver, platformOptions title, visibility public, madeForKids false, containsSyntheticMedia false, categoryId 27, tags. Never publishNow. Read it back with `get_post` include platformOptions. It uploads up to 15 minutes early as private and YouTube releases it on time, so pull a video at least 20 minutes before.
- Zernio `listAccountPosts` lists every video on the channel with its visibility. That is the proof a video is really public.
- Metricool (brand 9523956, 20 posts a month) holds YouTube for Jan 2 to 7 and Jan 15. After that it is the backup and a source of stats. Never put the same video in both.
- Steps per batch: copy the mp4 to outputs/post, upload to Buffer as storage (`upload_client_file`, under 100 MB), import that link with `vidiq_video_upload`, one `vidiq_social_post_draft_create` with both destinations and their own publishAt, check the answer, publish that revision, then `vidiq_social_post_list` and match every caption, date and account. Uploading straight to vidIQ storage is blocked from the workspace. `upload_client_file` refuses files from the daily run since Jan 2 2027. Use Buffer `upload_asset` with file name and exact size, then `curl --fail-with-body -X PUT --data-binary @file` to the link it returns (good for 30 minutes). Brock allowed uploads.buffer.com on Jan 2 2027 and it worked. Upload a copy of the original file: sending it to Brock first can change its size.
- Settings he approved: public, comments on, music usage confirmed, AI label off, 7 PM Mountain, one a day.
- Captions: lowercase, one line, blank line, 4 hashtags. TikTok #history #funnyhistory #historytok #learnontiktok. Instagram #history #funnyhistory #historyfacts #reels.
- Since Jan 1 2027 Brock wants this fully automated: a video that passes every check gets scheduled without asking, at least 4 days ahead, and he can pull any of them before its date. He never presses schedule.
- "one problem history nightly check v3" runs 7:34 PM Mountain every day.
- "one problem history video builder v2" runs daily at 10:13 AM Mountain. Its log is `HISTORY_PIPELINE.md`.
- Hold a video for its anniversary when it is close (Molasses, Jan 15).

Posted by hand before this: Rasputin, Mona Lisa, McDonald's Monopoly.
Scheduled: Beer Night Jan 2, Emu War Jan 3, Dancing Plague Jan 4, Violet Jessop Jan 5, Mike Malloy Jan 6, Berlin Wall Jan 7, Emperor Norton Jan 8, 1904 marathon Jan 9, Franz and Charlie Jan 10, Molasses Jan 15. Jan 11 to 14 is open.
