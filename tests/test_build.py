from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from check_navigation import check_navigation


class PortfolioBuildTest(unittest.TestCase):
    def test_build_publishes_all_pages_and_both_post_formats(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "site"
            build = subprocess.run(
                [sys.executable, "build.py", str(output)],
                capture_output=True, text=True, encoding="utf-8",
            )
            self.assertEqual(build.returncode, 0, build.stderr)
            check_navigation(output)
            for page, expected in {
                "index.html": "Mohaymen ICT",
                "experience/index.html": "<summary>",
                "education/index.html": "Differential Equations",
                "education/transcript/index.html": "Differential Equations",
                "awards/index.html": "Dataweekend Challenge",
                "books/index.html": "The Principles of Diffusion Models",
                "blog/index.html": "A small notebook",
                "blog/publishing-notes/index.html": "<pre><code",
                "blog/notebook-example/index.html": "Sum of squares: 30",
            }.items():
                with self.subTest(page=page):
                    self.assertIn(expected, (output / page).read_text(encoding="utf-8"))
            self.assertTrue((output / "blog/publishing-notes/checklist.txt").is_file())
            self.assertTrue((output / "blog/notebook-example/post.ipynb").is_file())
            home = (output / "index.html").read_text(encoding="utf-8")
            experience = (output / "experience/index.html").read_text(encoding="utf-8")
            self.assertIn('href="tel:+989394042214"', home)
            self.assertIn('href="/assets/Mohamad_Mahdi_Reisi_CV.pdf" download', home)
            self.assertTrue((output / "assets/Mohamad_Mahdi_Reisi_CV.pdf").is_file())
            self.assertIn('src="/assets/analytics.js"', home)
            self.assertTrue((output / "assets/analytics.js").is_file())
            self.assertFalse(any("ielts" in path.name.lower() for path in output.rglob("*.pdf")))
            self.assertIn('data-theme="dark"', home)
            self.assertIn("IELTS 7.5", home)
            self.assertEqual(experience.count("<summary>"), 5)
            self.assertIn("Recent work experience", home)
            self.assertIn("Software Motion", home)
            self.assertIn("GPA 18.39/20", home)
            for dates in ("Jun 2026 – Dec 2026", "Aug 2025 – Dec 2026"):
                self.assertIn(dates, home)
                self.assertIn(dates, experience)
            self.assertEqual(home.count('class="recent-job"'), 2)
            self.assertNotIn("Luft &amp; Sons", home)
            self.assertIn("Luft &amp; Sons", experience)
            blog = (output / "blog/index.html").read_text(encoding="utf-8")
            self.assertIn('src="/blog/notebook-example/cover.jpg"', blog)
            self.assertFalse((output / "blog/feed.xml").exists())
            self.assertIn('href="mailto:reisi.mhdmdi@gmail.com"', home)
            self.assertGreater(home.index('id="language-heading"'), home.index('class="degree-card"'))
            education = (output / "education/index.html").read_text(encoding="utf-8")
            self.assertEqual(education.count('class="teaching-row"'), 6)
            self.assertIn('href="https://github.com/mamadmr/Cloud-Assignment"', education)
            for slug in ("publishing-notes", "notebook-example"):
                post = (output / "blog" / slug / "index.html").read_text(encoding="utf-8")
                self.assertIn('src="/assets/analytics.js"', post)
                self.assertNotIn("Page view counter", post)
            self.assertNotIn('aria-label="Tags"', blog)
