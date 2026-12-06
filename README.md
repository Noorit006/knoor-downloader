<p align="center"><img src="assets/icon.png" width="96" alt="K.Noor Downloader icon"></p>

<h1 align="center">K.Noor Downloader</h1>

<p align="center">A free, simple video downloader for Windows.<br>
Paste a link, pick a quality, click Download.</p>

---

## Features

- Downloads public videos from **YouTube, Facebook and Instagram** (and the
  [many other sites yt-dlp supports](https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md))
- Quality: Best, 1080p, 720p, 480p, or **audio only (MP3)**
- Progress bar with speed and time left
- Optional playlist download
- Can use your browser's login (Edge, Firefox, Chrome, Brave) for videos that need you to be signed in
- **Update engine** button: keeps working when sites change
- No ads, no account, nothing sent anywhere except to the site you download from

## Download

Go to **[Releases](../../releases/latest)** and pick one:

| File | For |
|---|---|
| `KNoorDownloader-x.y.z-setup.exe` | Normal install, with Start menu and desktop shortcut. No admin rights needed. |
| `KNoorDownloader-x.y.z-portable.zip` | No install: unzip anywhere and run `KNoorDownloader.exe`. |

Windows 10 or 11, 64-bit.

> **"Windows protected your PC"?** The app is not code-signed yet, so
> SmartScreen warns about it. Click **More info → Run anyway**. You can check
> the file against `SHA256SUMS.txt` on the release page.

## How to use

1. Copy a video link from your browser.
2. Open K.Noor Downloader and click **Paste**.
3. Choose a quality and click **Download**.
4. Click **Open folder** to see the file (default: `Downloads\K.Noor Downloader`).

If a download fails, click **Update engine** and try again. For Instagram or
Facebook videos that need a login, choose your browser in **Login cookies from**.

## Please use it responsibly

Only download videos you own, that are freely licensed, or that you have
permission to download. Downloading may be against a site's terms of service
and against copyright law where you live. You are responsible for how you use
this tool. K.Noor Downloader does not and will not bypass DRM or private/
"view once" media.

K.Noor Downloader is not affiliated with YouTube, Google, Meta, Facebook or Instagram.

## Build from source

Needs Python 3.10+ (with the `py` launcher) and, for the installer, [Inno Setup 6](https://jrsoftware.org/isinfo.php).

```powershell
py -m pip install pyinstaller
powershell -ExecutionPolicy Bypass -File build.ps1
```

`build.ps1` downloads yt-dlp, FFmpeg (LGPL build) and Deno into `bin\`, builds
the `.exe`, and writes the portable zip, installer and checksums to `release\`.

To run without building: put the three tools in `bin\` and double-click
`Start Downloader.cmd`.

## License

K.Noor Downloader is MIT-licensed (see [LICENSE](LICENSE)). It ships yt-dlp
(Unlicense), FFmpeg (LGPL v3) and Deno (MIT) as separate programs; see
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
