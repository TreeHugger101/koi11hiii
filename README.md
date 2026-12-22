# KRL Aqua — Imported Japanese Koi Catalog

A Japanese watercolor & washi-paper catalog website for individual imported Koi carps, with swipeable photo cards, numbered pagination, a Cart with Estimated Total, and direct WhatsApp/Email inquiry.

---

## Hosting Free on GitHub Pages (Static `docs/` Folder)

The `docs/` folder contains a complete, 100% static build of the website ready for **GitHub Pages** with zero server required.

1. Create a new repository on GitHub and push this folder:
   ```bash
   git init
   git add .
   git commit -m "Initial KRL Aqua Koi catalog"
   git branch -M main
   git remote add origin https://github.com/<your-username>/<your-repo>.git
   git push -u origin main
   ```
2. On GitHub, open **Settings → Pages**.
3. Under **Build and deployment → Source**, choose **Deploy from a branch**.
4. Select branch **`main`** and folder **`/docs`**, then click **Save**.
5. Your site will be live at `https://<your-username>.github.io/<your-repo>/` within ~1 minute.

### Connecting a Google Sheet to Your GitHub Pages Site
1. In Google Sheets, go to **File → Share → Publish to web**, select your sheet tab, and choose **Comma-separated values (.csv)**.
2. Open `docs/config.js` and paste the CSV link into `googleSheetCsvUrl`, along with your WhatsApp number and email.
3. Commit and push — every time you add a Koi row or update `Length (cm)` in your Google Sheet, the live website updates automatically.
