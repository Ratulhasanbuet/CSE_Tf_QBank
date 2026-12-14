# CSE Term Final Question Bank (BUET CSE)

Topic-wise question banks for the BUET CSE term finals, collected from past papers and organised by chapter and subtopic. The source is LaTeX; every PDF is committed next to its `.tex` file.

**Read online:** https://ratulhasanbuet.github.io/CSE_Tf_QBank/

The website has two sections: **Question Bank** (the questions, with or without solutions) and **Book Style** (the textbook-style edition, see below). Each one lists the PDFs by term, with search, download links and the date of the last update. A link ending in `#book` opens the Book Style section directly. It is rebuilt automatically after every commit, so new and updated PDFs appear there without any extra step.

## Which PDF should I open?

Most courses come in up to four editions of the same question bank:

| Edition | File name | What it is |
|---|---|---|
| **Questions** | `COURSEQBank.pdf` | The questions only, grouped by topic. Good for quick practice. |
| **With solutions** | `COURSEQBank_with_solve.pdf` | The same questions, each followed by a worked solution. |
| **Book style** | `COURSEQBank_bookstyle.pdf` | A textbook-like layout (parts, chapters, contents page). Each subtopic is meant to open with the concepts needed to solve its problems, so it can be read as a study guide before practising. |
| **Book style with solutions** | `COURSEQBank_with_solve_bookstyle.pdf` | The book-style edition with worked solutions. |

Book style is currently available for the Level 2, Term 2 courses and is being extended to the other terms.

## Courses

| Term | Courses |
|---|---|
| **L1-T1** | CSE 101 Structured Programming, CSE 103 Discrete Mathematics, EEE 163 Introduction to Electrical Engineering, MATH 141 Calculus and ODE, PHY 129 Structure of Matter, Electricity and Magnetism |
| **L1-T2** | CHEM 113 Chemistry, CSE 105 Data Structures and Algorithms, CSE 107 Object Oriented Programming, MATH 143 Linear Algebra, MECHA 165 Basic Mechanical Engineering |
| **L2-T1** | CSE 205 Digital Logic Design, CSE 207 DSA II, CSE 215 Database, EEE 263 Electronic Circuits, MATH 241 Advanced Calculus |
| **L2-T2** | CSE 209 Computer Architecture, CSE 211 Theory of Computation, CSE 213 Software Engineering, CSE 219 Signals and Linear Systems, MATH 243 Probability and Statistics |

Questions are tagged with the course, term and session of the original paper, and repeated questions list their other years.

## Repository layout

```
L1-T1/ L1-T2/ L2-T1/ L2-T2/    one folder per term: .tex sources, PDFs, images
site/build_site.py             builds the website from the PDFs
site/config.json               site title, hidden files and display names
.github/workflows/pages.yml    publishes the website on every push to main
```

## Updating the website

1. Compile the `.tex` file and commit the new PDF together with it.
2. Push to `main`. GitHub Actions rebuilds the website in about a minute or two.

A new term folder named like `L3-T1` is picked up automatically. `site/config.json` controls what is shown:

- `exclude`: PDFs that must not appear on the website,
- `names`: a nicer display name for a file, for example `"L2-T2/MATHQBank.pdf": "MATH 243"`.

Only PDFs are published; `.tex` files and images stay in the repository.

## Building a PDF yourself

Each `.tex` file is self-contained within its term folder (shared style file and `images/` folder). Compile it with XeLaTeX, twice so that the contents page is correct:

```
xelatex CSE209QBank_bookstyle.tex
xelatex CSE209QBank_bookstyle.tex
```

## Credits

Question curation, organisation and LaTeX typesetting: **Md Ratul Hasan**. NotebookLM, Claude and Gemini were used for question extraction, typesetting help, diagram generation and drafting solutions.

## Special thanks

- **Dibya Saha** (2405049)
- **Ibtasam Haider Riddho** (2505009)

They worked with me on some of the courses in this question bank.

## Accuracy

The question banks are work in progress, and the solutions are drafted with AI assistance, so mistakes are possible. Please check a solution against your own working and your course material before relying on it. If you find an error or a missing question, open an issue on this repository.
