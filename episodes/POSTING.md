# Posting One Problem History (set up Jan 1 2027)

- Instagram and TikTok @oneproblemhistory are linked in vidIQ and scheduled there, free. Leave Spawn keeps TikTok and Instagram on Buffer and YouTube on vidIQ. Never mix the two.
- YouTube runs through Metricool (connected to Claude Jan 1 2027): brand 9523956, channel UCSwg5YMc2T4Iuf3Htlgd26w, free plan, 1 brand, 20 posts a month. Use `createScheduledPost` with the Buffer storage link as media, type short, public, category EDUCATION, madeForKids false, isAiGeneratedContent false, autoPublish true. Only YouTube goes there, so the 20 last. Past 20 in a month, Brock uploads in YouTube Studio. First Metricool post is Beer Night, Jan 2: confirm it is public, not locked private.
- Steps per batch: copy the mp4 to outputs/post, upload to Buffer as storage (`upload_client_file`, under 100 MB), import that link with `vidiq_video_upload`, one `vidiq_social_post_draft_create` with both destinations and their own publishAt, check the answer, publish that revision, then `vidiq_social_post_list` and match every caption, date and account. Uploading straight to vidIQ storage is blocked from the workspace.
- Settings he approved: public, comments on, music usage confirmed, AI label off, 7 PM Mountain, one a day.
- Captions: lowercase, one line, blank line, 4 hashtags. TikTok #history #funnyhistory #historytok #learnontiktok. Instagram #history #funnyhistory #historyfacts #reels.
- Since Jan 1 2027 Brock wants this fully automated: a video that passes every check gets scheduled without asking, at least 4 days ahead, and he can pull any of them before its date. He never presses schedule.
- "one problem history nightly check v2" runs 7:34 PM Mountain every day.
- "one problem history video builder" runs daily at 10:13 AM Mountain. Its log is `HISTORY_PIPELINE.md`.
- Hold a video for its anniversary when it is close (Molasses, Jan 15).

Posted by hand before this: Rasputin, Mona Lisa, McDonald's Monopoly.
Scheduled: Beer Night Jan 2, Emu War Jan 3, Dancing Plague Jan 4, Violet Jessop Jan 5, Mike Malloy Jan 6, Berlin Wall Jan 7, Molasses Jan 15. Jan 8 to 14 is open.
