# Browsing the web in Tinydroid

Tinydroid has no web engine of its own: a WebView is drawn by the Chrome or
Chromium of the host computer, running headless (see
[usage.md](usage.md#web-pages-in-apps)). Comfortable browsing therefore needs
two things: a host browser Tinydroid can find, and a browser app inside
Tinydroid that is built on WebView.

## A host browser without sudo

On a server or NAS where you cannot install packages, unpack
[Chrome for Testing](https://googlechromelabs.github.io/chrome-for-testing/)
into your home folder:

```sh
cd ~
curl -LO https://storage.googleapis.com/chrome-for-testing-public/<version>/linux64/chrome-linux64.zip
unzip chrome-linux64.zip        # gives ~/chrome-linux64/chrome
~/chrome-linux64/chrome --version
```

Tinydroid looks for a host browser in this order:

1. `TINYDROID_BROWSER`, if set (an empty value means: no browser);
2. `chromium`, `google-chrome`, `chrome`, Edge, Brave, … on the `PATH`;
3. `~/chrome-linux64/chrome`, `~/.local/share/chrome-linux64/chrome`,
   `~/.local/bin/chrome`, and `chrome-linux64/chrome` next to the
   `tinydroid` program;
4. the usual system places (`/opt/google/chrome/chrome`, `/snap/bin/chromium`, …).

To be explicit, name it yourself:

```sh
TINYDROID_BROWSER=$HOME/chrome-linux64/chrome ./tinydroid --serve 8180 --net
```

The headless Chrome takes roughly 240 MB while a page is visible; that memory
is the host browser's, not Tinydroid's.

## Memory budget

Browsing needs more room than the old 50 MB default, so the default budget is
now 1536 MB and the device reports 4096 MB of RAM to apps. On a small host,
lower it again with `--budget MB`; `--no-pack` stops Tinydroid from packing
unused memory, which helps when pages stay open for a long time:

```sh
./tinydroid --budget 1536 --no-pack --serve 8180 --net
```

The home screen shows the budget it was started with (the
`tinydroid.budget` system property).

## A browser app inside Tinydroid

Use a WebView-based browser, for example
[Lightning Browser](https://f-droid.org/packages/acr.browser.lightning/)
from F-Droid: drop its APK into the window, or copy it into
`storage/data/app`. Its pages are drawn by the host Chrome above.

The Firefox and Chrome **APKs** do not work: both start child processes
(Gecko's GPU/content processes, Chrome's renderer processes), and Tinydroid
runs everything in one process, so they stop as soon as a page opens. That is
a limitation of the compatibility layer, not of the memory budget.
