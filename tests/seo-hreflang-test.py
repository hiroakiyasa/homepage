"""Regression checks for valid x-default selectors without weakening reciprocity."""
from pathlib import Path
import importlib.util, tempfile, unittest
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('seo_audit',ROOT/'scripts/seo/audit.py')
seo=importlib.util.module_from_spec(spec);spec.loader.exec_module(seo)
BASE='https://trailfusionai.com'
class HreflangTests(unittest.TestCase):
    def findings(self, documents):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/'sitemap.xml').write_text('<urlset>'+''.join('<url><loc>'+BASE+url+'</loc></url>' for url in documents)+'</urlset>')
            for url,alternates in documents.items():
                path=root/url.strip('/')/'index.html';path.parent.mkdir(parents=True,exist_ok=True)
                links=''.join('<link rel="alternate" hreflang="'+code+'" href="'+BASE+target+'">' for code,target in alternates)
                path.write_text('<html><head><title>'+url+'</title><meta name="description" content="Example"><link rel="canonical" href="'+BASE+url+'">'+links+'</head><body><h1>Example</h1></body></html>')
            return seo.audit(root)['findings']
    def test_selector_returns_through_x_default(self):
        links=[('en','/en/'),('ja','/ja/'),('x-default','/')]
        result=self.findings({'/':links,'/en/':links,'/ja/':links})
        self.assertFalse([f for f in result if f['severity']=='error'])
    def test_missing_selector_return_is_rejected(self):
        links=[('en','/en/'),('x-default','/')]
        result=self.findings({'/':links,'/en/':[('en','/en/')]})
        self.assertTrue(any(f['code']=='hreflang_missing_return' for f in result))
    def test_ordinary_page_cannot_use_wrong_default_as_return(self):
        result=self.findings({'/en/':[('en','/en/'),('ja','/ja/')],
                              '/ja/':[('ja','/ja/'),('x-default','/en/')]})
        self.assertTrue(any(f['code']=='hreflang_missing_return' for f in result))
if __name__=='__main__':unittest.main()
