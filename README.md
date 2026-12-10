# Mohamad Mahdi Reisi · Portfolio

A static portfolio with Home, Education, Experience, Blog, Books, and Awards pages. The publishing workflow builds the `redesign` branch for [mamadmr.github.io](https://mamadmr.github.io/).

## Publish a post

1. Create a folder such as `blog/my-new-post/`. The folder name becomes the URL slug and accepts lowercase letters, digits, and hyphens.
2. Add `post.json` with a title and an ISO date. A summary and cover image are optional. Posts without a cover use the default thumbnail.

   ```json
   {
     "title": "My new post",
     "date": "2026-12-10",
     "summary": "A short preview for the blog listing.",
     "cover": "images/cover.jpg",
     "cover_alt": "Description of the cover image"
   }
   ```

3. Add either `post.md` or `post.ipynb`. Run notebook cells locally and save their outputs before committing. The site displays the saved cells and outputs as static HTML.
4. Put figures, data, and downloads inside the same folder and link to them with relative paths, such as `![Results](images/results.png)` or `[Data](data/results.csv)`. Files in the post folder are public after deployment.
5. Commit the folder and run `git push origin redesign`. The build finds the post automatically and orders the blog newest first.

The `blog/publishing-notes/` and `blog/notebook-example/` folders show both formats. To update a post, edit its files and push again. Keep its folder name to preserve its URL.

## Preview locally

Use Python 3.12 or newer. On Windows, use `py` if `python` opens the Microsoft Store.

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests
python build.py
python -m http.server 8000 --directory _site
```

Open [localhost:8000](http://localhost:8000/). The builder expects an empty output directory. For another preview, clear the generated `_site` directory or build and serve a fresh directory.

Profile data lives in `content/profile.json`, with the transcript table in `content/transcript.md`. Page layouts are in `templates/` and the stylesheet is in `assets/site.css`.

Each teaching assistantship has a Markdown write-up in `content/teaching/`. The `slug` in `content/profile.json` matches the Markdown filename. Add descriptions, lists, and GitHub links directly in the write-up.

Each published blog post uses [Hits](https://hits.sh/about/) for its own page-view count. The counter starts when the badge is first loaded and uses the post URL as its key.

Add book entries to the `reading` or `read` array in `content/books.json`. Use `title` and `author`, with an optional `url` and `note`.

The blog publishes an [RSS feed](https://mamadmr.github.io/blog/feed.xml) on every deployment. To offer email subscriptions, connect the feed to a service such as [follow.it](https://follow.it/features-and-pricing) and use the subscription link or form provided by that service.

## GitHub Pages setup

In repository **Settings → Pages**, choose **GitHub Actions** as the publishing source. If the **github-pages** environment restricts deployments by branch, allow `redesign` in **Settings → Environments → github-pages**. The next push to `redesign` builds and deploys the site. [GitHub Pages publishing settings](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site).
