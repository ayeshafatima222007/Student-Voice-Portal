# Production report

**How it was made.** Every feature was checked in the code first. The portal then ran on a separate computer with a throwaway database full of made-up people and complaints, and a real Chrome browser was recorded while it went through the real pages. The animation, music and sound effects were made for this film.

**What is real.** All portal pages, clicks, messages, reference IDs, the printed report and the CSV rows come from the running portal. The animated charts use the numbers that the portal's own API returned, and the film says that they are demonstration data.

**What is drawn.** The problem scene, the category routes, the safeguards, the architecture and the credits are motion graphics.

**Files.**

| File | Size | Details |
|---|---|---|
| `student-voice-portal-demo.mp4` | 39 MB | 1920x1080, 30 FPS, H.264, AAC, 3 min 34 s |
| `student-voice-portal-demo-web.mp4` | 9.7 MB | 1280x720, 30 FPS, small enough for GitHub's 10 MB limit |

**What was checked.** Frames from the whole final film were looked at, from the first second to the last. A speech recognition program listened to the final sound, with the music, and understood all 38 lines. The loudness is -16 LUFS and the sound never clips. The last frame is fully black.

## Limits to know

- The narrator is a computer voice, not a person.
- The campus pictures are the drawings that the website already uses. The repository has no photos of the campus.
- The browser's own confirmation boxes (before Reject, Suspend and Reset) and the open list of a dropdown can't be recorded this way, so they are not visible.
- The Edit forms for student and sub admin accounts, the "too many wrong tries" message and the super admin's Notifications page are not shown.
- The live website and its database were not used or changed.
