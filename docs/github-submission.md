# GitHub submission setup

The recommended submission branch is `main`.

After extracting the project archive and opening a terminal in the `promptguard-ai` directory:

```bash
git init -b main
git add .
git commit -m "Build PromptGuard AI hackathon submission"
git remote add origin https://github.com/YOUR_GITHUB_USERNAME/promptguard-ai.git
git push -u origin main
```

Create an empty GitHub repository named `promptguard-ai` first. Do not commit `backend/.env`; the root `.gitignore` excludes environment secrets. Submit the resulting repository URL and branch name `main`.
