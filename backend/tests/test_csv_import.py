from unittest import TestCase
from app.csv_import import parse_csv,digest_rows,ImportErrorDetail

HEADER='date,direction,category,amount_inr,note\n'
LINE='2026-12-01,expense,Food,12.34,"Lunch, tea"\n'


class CsvParserTests(TestCase):
    def test_bom_quoted_note_and_exact_minor_units(self):
        rows=parse_csv('\ufeff'+HEADER+LINE)
        self.assertEqual(rows[0].amount_minor,1234)
        self.assertEqual(rows[0].note,'Lunch, tea')
        self.assertEqual(digest_rows(rows),digest_rows(parse_csv((HEADER+LINE).replace('\n','\r\n'))))
        self.assertNotEqual(digest_rows(rows),digest_rows(parse_csv(HEADER+LINE.replace('12.34','12.35'))))

    def test_invalid_rows_rejected(self):
        for body in (HEADER,HEADER+LINE*201,HEADER+LINE.replace('12.34','1.234'),HEADER+LINE.replace('Food','Unknown'),
                     HEADER+LINE.replace('2026-12-01','2026-02-30'),HEADER+LINE.replace('12.34','0'),HEADER+'broken',
                     HEADER+LINE.replace('"Lunch, tea"','"unfinished'),HEADER+'x'*131072):
            with self.subTest(body=body[:65]),self.assertRaises(ImportErrorDetail):parse_csv(body)
