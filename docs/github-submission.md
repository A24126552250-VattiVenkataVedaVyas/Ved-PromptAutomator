# GitHub submission

The submission branch is `main`. The submission form needs only the repository URL and the branch name.

```bash
git add .
git commit -m "Optimize PromptAutomator: performance, error handling and security"
git push origin main
```

Never commit `backend/.env`; the root `.gitignore` excludes it. Commit `frontend/package-lock.json`
(regenerate it with `npm install` after changing dependencies) so `npm ci` and CI are reproducible.
