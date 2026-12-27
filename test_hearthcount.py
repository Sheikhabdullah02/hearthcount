import tempfile
import unittest
from pathlib import Path

from hearthcount import clean

HEADER = "House Number,Street,First Name,Surname,Age,Relationship,Marital Status,Gender,Occupation,Infirmity,Religion\n"


class Clean(unittest.TestCase):
    def test_bad_ages_and_repeated_rows(self):
        rows = ["1,High Street,Ann,Lee,34,Head,Single,Female,Baker,None,None",
                "1,High Street,Ann,Lee,34, Head ,Single,Female,Baker,None,None",  # the same person, with spaces
                "2,High Street,Bob,Ray,150,Head,Single,Male,Retired,None,None",
                "3,High Street,Cat,Fox,unknown,Head,Single,Female,Student,None,None",
                "4,High Street,Dan,Orr,0,Child,,Male,Child,None,None"]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "census.csv"
            path.write_text(HEADER + "\n".join(rows))
            df = clean(path)
        self.assertEqual(df["first"].tolist(), ["Ann", "Bob", "Cat", "Dan"])
        self.assertEqual(df["age"].isna().tolist(), [False, True, True, False])  # a baby aged 0 is kept
        self.assertEqual(df["infirmity"].tolist(), ["None"] * 4)  # the word None is an answer, not a gap


if __name__ == "__main__":
    unittest.main()
