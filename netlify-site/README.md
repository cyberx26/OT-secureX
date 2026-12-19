# OT SecureX static dashboard

This folder is a standalone, dependency-free static SOC dashboard demo. It does not call the Flask service, load third-party assets, capture network traffic, run the saved AI models, or perform security actions. The alerts, asset metrics, charts, and prediction panel are illustrative. The flow estimator uses simple browser-side example thresholds, not the IDS model.

## Deploy directly to Netlify

### Drag and drop

1. Open Netlify and choose **Add new site → Deploy manually** (or open the manual deploy page for your account).
2. Drag the complete `netlify-site` folder into the deploy drop area.
3. Wait for the static deploy to finish, then open the generated HTTPS URL.

### Deploy from the project with Netlify CLI

From the OT SecureX project root, after installing/logging in to Netlify CLI:

```powershell
netlify deploy --dir netlify-site --prod
```

No build command or package installation is needed. The publish directory is `netlify-site`; it contains `index.html`, CSS/JS assets, and Netlify security-header configuration.

### Link the repository

If configuring a site from the Git repository, set the publish directory to `netlify-site` and leave the build command empty. The `netlify.toml` in this folder sets `.` as its publish directory when this folder is selected as the Netlify base directory.

## Local preview

From this folder:

```powershell
py -m http.server 8000 --bind 127.0.0.1
```

Visit `http://127.0.0.1:8000`. Static-site interactions are local to the browser. Alert state may be saved in that browser's local storage; it is not shared with the Flask application.

## Included interactions

- Filter the sample alert table by severity.
- Mark sample alerts resolved and persist that display state in local storage.
- Add clearly identified synthetic demo alerts.
- Change the illustrative traffic chart range.
- Run a simple illustrative flow-feature risk estimate.
- Export the current demo alert list and sample metrics as JSON.
- Dismiss the demo notice and use the responsive mobile navigation.

Do not treat this public static demo as an authenticated SOC, a production security product, or an interface for real operational technology.
