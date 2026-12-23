# Deployment

The app runs on Azure App Service. GitHub Actions deploys every change that reaches `main` once the tests pass. The workflow is `.github/workflows/tests.yml`.

The repository owner does this setup once, because it needs access to the repository settings.

## 1. Create the web app

1. Sign up for Azure for Students with a university email, through the GitHub Student Developer Pack.
2. In the Azure portal, create a **Web App** with these choices:
   - Publish: **Code**
   - Runtime stack: **Python 3.12**
   - Operating system: **Linux**
   - Pricing plan: **Free F1**
   - Basic authentication: **Enable**. The deployment credentials below depend on it.
3. If Azure refuses the region, choose another one. Student subscriptions allow only some regions.

## 2. Configure it

Under **Settings > Environment variables**, add:

| Name | Value | Reason |
| --- | --- | --- |
| `SCM_DO_BUILD_DURING_DEPLOYMENT` | `true` | Installs the packages in `requirements.txt` |
| `DATABASE` | `/home/data/student_tasks.sqlite3` | `/home` is kept when the app is redeployed; the app folder is not |
| `WEBSITE_WEBDEPLOY_USE_SCM` | `true` | Enables publish-profile configuration for Linux App Service |

Under **Settings > Configuration**, set the startup command. Azure does not find `main.py` by itself.

```text
gunicorn --bind=0.0.0.0 --timeout 600 main:app
```

Save, and let the app restart.

## 3. Connect GitHub

1. On the web app's Overview page, choose **Download publish profile**. This file is a password: never commit it or send it in a chat.
2. In the repository, open **Settings > Secrets and variables > Actions**.
3. On the **Secrets** tab, add `AZURE_WEBAPP_PUBLISH_PROFILE` with the whole content of the file.
4. On the **Variables** tab, add `AZURE_WEBAPP_NAME` with the web app's name.

Until the variable exists, the deploy job is skipped and only the tests run.

## 4. Deploy

Merge a pull request, or open the last run on `main` in the **Actions** tab and choose **Re-run all jobs**. When the deploy job is green, open the web app's address and add a task. Then put the address in the README.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| Azure's default page appears | The startup command |
| `ModuleNotFoundError: flask` in the log | `SCM_DO_BUILD_DURING_DEPLOYMENT` |
| Tasks disappear after a deployment | `DATABASE` starts with `/home/` |
| Deploy job fails with 401 | Basic authentication is on, and the publish profile is current |
| First visit is slow | Normal: the free plan sleeps when nobody is using it |
