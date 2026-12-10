# Stratex demo archive reader execution

Related to UTP-094 archive reads and subsequent recovery work. [Review-branch product fix and regression](https://github.com/surendra2304/FRIDAY-Universe/commit/b26e665ab991b10d3fa90085479770d5f453b280).

The actual reader and its duplicate lookup ran against a disposable synthetic JSONL archive containing null, a number, an array, a string, a malformed line, and a valid DEMO fixture record. Before the fix, a null record crashed lookup before it reached the valid fill. Afterward the reader reported five invalid rows, retained the valid fill and its fee, returned the correct present and absent lookup results, and did not modify archive bytes. The new case and fourteen existing archive recovery/side checks passed. No exchange, account, API key, order, or deployment was used.
