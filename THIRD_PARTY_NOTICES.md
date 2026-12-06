# Third-party software

K.Noor Downloader's own code is MIT-licensed (see `LICENSE`). The release
packages also ship these separate programs, unmodified, in the `bin` folder.
Each keeps its own license; full texts are in the `licenses` folder.

| Program | Used for | License | Source code |
|---|---|---|---|
| yt-dlp | Reads video pages and downloads the streams | The Unlicense (public domain) | https://github.com/yt-dlp/yt-dlp |
| FFmpeg 9.1 (LGPL build by BtbN) | Joins video and audio, converts to MP3 | GNU LGPL v3 | https://github.com/FFmpeg/FFmpeg · build scripts: https://github.com/BtbN/FFmpeg-Builds |
| Deno | JavaScript runtime yt-dlp needs for YouTube | MIT | https://github.com/denoland/deno |

FFmpeg is a separate executable that K.Noor Downloader starts as its own
process; it is not linked into K.Noor Downloader. You may replace `bin\ffmpeg.exe`
with any other FFmpeg build. The FFmpeg build shipped here was configured
without `--enable-gpl` and without `--enable-nonfree`.

yt-dlp's Windows executable bundles its own dependencies; see
https://github.com/yt-dlp/yt-dlp/blob/master/THIRD_PARTY_LICENSES.txt

K.Noor Downloader is not affiliated with or endorsed by YouTube, Google, Meta,
Facebook or Instagram. Those names are trademarks of their owners.
