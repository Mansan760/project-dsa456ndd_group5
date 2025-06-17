# Prompts log

This file logs the tool/prompts you used and the results.  A small note on whether it was successful, choices you made and what was used.

## Example (can be deleted):

|AI tool name|prompt | result | alterations |
|---|---|---|---|
|gh copilot|what do you use to read in csv files in python| csv module or pandas | rejected pandas as it is not allowed |
|gh copilot|write a function that is passed the name of a csv file and will return the data set of that file| read_csv_file(file_name) | updated to account for utf-8 formatting |

<<<<<<< HEAD
## Team-Member1-Name
=======
## Vishal Singh
>>>>>>> 3c82b03634b8752a2dd304cb8fc679c8cb04c6ce


|AI tool name|prompt | result | alterations |
|---|---|---|---|
<<<<<<< HEAD
|   |   |   |   |


## Team-Member2-Albin Parajuli


| AI tool name | prompt                                                                 | result                                | alterations                    |
|--------------|------------------------------------------------------------------------|---------------------------------------|--------------------------------|
| ChatGPT      | How to convert various date formats to dd-Mon-yyyy in Python           | Suggested using `datetime.strptime()` | Will use fallback for broken/missing |
| ChatGPT      | How to clean CSV date ranges and format them as 'dd-Mon-yyyy to dd-Mon-yyyy' | Gave examples using split and join     | Will wrap into date_cleaner() function |


## Team-Member3-Name
=======
|Microsoft coPilot|  write a function name to normalize where name formatting is not consistent | normalize_name(name)  |  can use to fix cases and insert space where required |
|GH coPilot| can you format my markdown  | inserted missing spaces and formatting |  integrated formatting into the main file  |

## Albin Parajuli
>>>>>>> 3c82b03634b8752a2dd304cb8fc679c8cb04c6ce


|AI tool name|prompt | result | alterations |
|---|---|---|---|
<<<<<<< HEAD
|   |   |   |   |

## Team-Member4-Name
=======
|GH coPilot|How to check for duplicate rows by name and DOB across two CSV files| Suggested using nested loops and comparing strings | Used split(',') to read lines and match name+dob only |
|GH coPilot| How to convert various date formats to dd-Mon-yyyy in Python | Suggested using datetime.strptime() | Will use fallback for broken/missing |

## Mansan Silwal
>>>>>>> 3c82b03634b8752a2dd304cb8fc679c8cb04c6ce


|AI tool name|prompt | result | alterations |
|---|---|---|---|
|   |   |   |   |
