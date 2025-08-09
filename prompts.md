# Prompts log

This file logs the tool/prompts you used and the results. A small note on whether it was successful, choices you made and what was used.

## Example (can be deleted):

| AI tool name | prompt | result | alterations |
|---|---|---|---|
| gh copilot | what do you use to read in csv files in python | csv module or pandas | rejected pandas as it is not allowed |
| gh copilot | write a function that is passed the name of a csv file and will return the data set of that file | read_csv_file(file_name) | updated to account for utf-8 formatting |

---

## Vishal Singh

| AI tool name | prompt | result | alterations |
|---|---|---|---|
| Microsoft Copilot | write a function name to normalize where name formatting is not consistent | normalize_name(name) | can use to fix cases and insert space where required |
|GH CoPilot| can you format my markdown  | inserted missing spaces and formatting |  integrated formatting into the main file  |
|Microsoft CoPilot| how to import another python file? | use import filename | used to import prototypes


---

## Albin Parajuli

| AI tool name | prompt | result | alterations |
|---|---|---|---|
| ChatGPT | How to convert various date formats to dd-Mon-yyyy in Python | Suggested using `datetime.strptime()` | Will use fallback for broken/missing |
| ChatGPT | How to clean CSV date ranges and format them as 'dd-Mon-yyyy to dd-Mon-yyyy' | Gave examples using split and join | Will wrap into `date_cleaner()` function |

---

## Mansan Silwal

| AI tool name | prompt | result | alterations |
|---|---|---|---|
| GH Copilot | How to convert various date formats to dd-Mon-yyyy in Python | Suggested using `datetime.strptime()` | Will use fallback for broken/missing |
| GH Copilot | How to clean ranges like yyyy–yyyy into 'dd-Mon-yyyy to dd-Mon-yyyy' | Suggested custom parser with strptime | Will convert only when both dates valid |

# -Milestone 2

## Mansan Silwal

| AI tool name | prompt                                                              | result                           | alterations                                     |
| ------------ | ------------------------------------------------------------------- | -------------------------------- | ----------------------------------------------- |
| ChatGPT      | Draft ms2-analysis.md (assumptions, data structures, runtime)       | Got a template matching our repo | Tweaked wording to match our code & tasks       |
| ChatGPT      | Implement CSV-only MS2 pipeline (games normalize, age, medal tally) | Provided project.py              | Kept built-ins only; adjusted header candidates |

## Albin Parajuli
| AI tool name | prompt                                             | result                                          | alterations                                               |
| ------------ | -------------------------------------------------- | ----------------------------------------------- | --------------------------------------------------------- |
| ChatGPT      | Add Paris merges: athletes/events/medallists/teams | Provided merge functions + team medal expansion | Kept defensive header lookups; minor edits after test run |



