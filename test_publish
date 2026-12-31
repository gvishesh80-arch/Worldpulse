import datetime as dt
import tempfile
import unittest
from pathlib import Path
from scripts import publish as p
class PublisherTests(unittest.TestCase):
    def setUp(self): self.now=dt.datetime(2026,12,30,8,tzinfo=p.UTC)
    def row(self,i): return dict(title=f'Story {i}',link=f'https://example.org/{i}',category='Science',source='Fixture',date=self.now.isoformat())
    def test_limit_duplicates(self): self.assertEqual(len(p.select([self.row(i) for i in range(30)]+[self.row(0)],self.now)),20)
    def test_stale(self):
        r=self.row(1);r['date']=(self.now-dt.timedelta(days=3)).isoformat();self.assertEqual(p.select([r],self.now),[])
    def test_parse(self):
        xml=b'<rss><channel><item><title>Valid</title><link>https://www.bbc.co.uk/a</link><pubDate>Wed, 30 Dec 2026 08:00:00 GMT</pubDate></item><item><title>Bad</title></item></channel></rss>'
        self.assertEqual(len(p.parse_feed(xml,'World','BBC')),1)
    def test_build_archive_escape(self):
        with tempfile.TemporaryDirectory() as d:
            docs=Path(d);r=self.row(1);r['title']='<script>alert(1)</script>';p.build([r],self.now,docs);p.build([r],self.now+dt.timedelta(days=1),docs)
            self.assertIn('&lt;script&gt;', (docs/'index.html').read_text());self.assertEqual(len(list((docs/'editions').glob('*.html'))),2);self.assertIn('2026-12-30', (docs/'archive.html').read_text())
    def test_publisher_domains(self):
        self.assertTrue(p.publisher_url('https://www.bbc.co.uk/news','BBC'))
        for url in ('https://bbc.co.uk.evil.example/a','https://evil.example/a','http://bbc.co.uk/a','https://user@bbc.co.uk/a'):
            self.assertFalse(p.publisher_url(url,'BBC'))
    def test_empty(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError): p.build([],self.now,Path(d))
if __name__=='__main__': unittest.main()
