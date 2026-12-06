import pandas
import json
from openai import OpenAI

client = OpenAI(api_key="AQ.Ab8RN6JrkwWV7523Gt2OiiRSsBHWLZ19GPpAWOm3a3Ph4lRdwg")
def printingNumber(num):
   print(num)

def readFile(fileLocation):
  try:
    db = pandas.read_excel(fileLocation)
    print(fileLocation)
    return db
  except Exception as e:
    return "Invalid File Path"  

def printContent(fileLocation):
    db = readFile(fileLocation)
    print(db)

def createPivot(fileLocation, index_row, columns, value):
    db = readFile(fileLocation)
    pivot_table = pandas.pivot_table(db, index=index_row, columns=columns, values=value, aggfunc='sum')
    print(pivot_table)

def addColumn(fileLocation, column_name, columns):
    db = readFile(fileLocation)
    db[column_name] = db[columns].sum(axis=1)
    db.to_excel(fileLocation, index=False)
    print(db)

def deleteColumn(fileLocation, column_name):
    db = readFile(fileLocation)
    try:
        db.drop(columns=column_name, inplace=True)
        db.to_excel(fileLocation, index=False)
    except Exception as e:
        print(f"Column(s) '{column_name}' does not exist in the DataFrame.")
    db.to_excel(fileLocation, index=False)
    print(db)

def sortValues(fileLocation, column_name, ascending=True):
    db = readFile(fileLocation)
    db.sort_values(by=column_name, ascending=ascending, inplace=True)
    db.to_excel(fileLocation, index=False)
    print(db)

messages = [ {
            "role": "system",
            "content": "You are an AI who assists in the analysis of Excel files. You will be provided with the contents of an Excel file and a user request. Your task is to analyze the data and provide insights or answers based on the user's request."
        }]

TOOLSCHEMA = [
   {
        "type": "function",
        "function": {
           "name": "readFile",
            "description": "Reads an Excel file and use its contents to complete tasks asked by the user.",
            "parameters": {
                "type": "object",
                "properties": {
                    "fileLocation": {
                        "type": "string",
                        "description": "The path to the Excel file to be read."
                    }
                },
                "required": ["fileLocation"]
            }
        }
   },
   {
        "type": "function",
        "function": {
            "name": "printingNumber",
            "description": "Prints a number to the console.",
            "parameters": {
                "type": "object",
                "properties": {
                    "num": {
                        "type": "integer",
                        "description": "The number to be printed."
                    }
                },
                "required": ["num"]
            }
        }
   },
   {
           "type": "function",
           "function": {
               "name": "printContent",
               "description": "Prints the contents of an Excel file to the console.",
               "parameters": {
                   "type": "object",
                   "properties": {
                       "fileLocation": {
                           "type": "string",
                           "description": "The path to the Excel file whose contents are to be printed."
                       }
                   },
                   "required": ["fileLocation"]
               }
           }
      },
    {
            "type": "function",
            "function": {
                "name": "createPivot",
                "description": "Creates a pivot table from the data in an Excel file.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "fileLocation": {
                            "type": "string",
                            "description": "The path to the Excel file from which to create the pivot table."
                        },
                        "index_row": {
                            "type": "string",
                            "description": "The rows for the pivot table."
                        },
                        "columns": {
                            "type": "string",
                            "description": "The columns for the pivot table."
                        },
                        "value": {
                            "type": "string",
                            "description": "The values for boxes insidethe pivot table."
                        }
                    },
                    "required": ["fileLocation", "index_row", "columns", "value"]
                }
            }
    },
    {
            "type": "function",
            "function": {
                "name": "addColumn",
                "description": "Adds a new column that is a sum of other columns to an Excel file.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "fileLocation": {
                            "type": "string",
                            "description": "The path to the Excel file to which to add the column."
                        },
                        "column_name": {
                            "type": "string",
                            "description": "The name of the new column."
                        },
                        "columns": {
                            "type": "array",
                            "items": {
                                "type": "string"
                            },
                            "description": "The names of the columns to be summed."
                        }
                    },
                    "required": ["fileLocation", "column_name", "columns"]
                }
            }
    },
    {
            "type": "function",
            "function": {
                "name": "deleteColumn",
                "description": "Deletes a column from an Excel file.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "fileLocation": {
                            "type": "string",
                            "description": "The path to the Excel file from which to delete the column."
                        },
                        "column_name": {
                            "type": "string",
                            "description": "The name of the column to be deleted."
                        }
                    },
                    "required": ["fileLocation", "column_name"]
                }
            }
    },
    {
            "type": "function",
            "function": {
                "name": "sortValues",
                "description": "Sorts the rows in a column of an Excel file.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "fileLocation": {
                            "type": "string",
                            "description": "The path to the Excel file to sort."
                        },
                        "column_name": {
                            "type": "string",
                            "description": "The name of the column to sort."
                        },
                        "ascending": {
                            "type": "boolean",
                            "description": "Whether to sort in ascending order (true) or descending order (false)."
                        }
                    },
                    "required": ["fileLocation", "column_name"]
                }
            }
    },
]





while True:
    request = input("Enter your request (or type 'exit' to quit): \n")
    if request.lower() == 'exit':
        print("Exiting the program.")
        break
    messages.append( {"role": "user", "content": request} )

    try:
        response = client.chat.completions.create(
                model="gpt-6-luna",
                tools = TOOLSCHEMA,
                messages=messages,
                reasoning_effort = "none"
        )
        response_message = response.choices[0].message
        messages.append(response_message)
    except Exception as e:
        print("Error processing the response:", e)
    tool_calls = response_message.tool_calls
    if tool_calls:
       for tool_call in tool_calls:
          messages.append({"role": "tool", "name": tool_call.function.name, "content": f"{response_message.content}", 'tool_call_id': tool_call.id})
          function_name = tool_call.function.name
          function_args = json.loads(tool_call.function.arguments)
          if function_name == "printingNumber":
              printingNumber(**function_args)
          elif function_name == "readFile":
              readFile(**function_args)
          elif function_name == "printContent":
              printContent(**function_args)
          elif function_name == "createPivot":
              createPivot(**function_args)
          elif function_name == "addColumn":
              addColumn(**function_args)
          elif function_name == "deleteColumn":
              deleteColumn(**function_args)
          elif function_name == "sortValues":
              sortValues(**function_args)
    else:
        print(response_message.content)

