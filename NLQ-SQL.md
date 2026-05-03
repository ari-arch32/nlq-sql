NLQ-SQL

The information about this PoC is to make a single chat application that translates natural language query to sql.  
The object of this PoC is to make a chatbot in order to perform query information to excel documents.

The flow is the next one:

User \-\> upload excel files  
System \-\> load those excel files in an sql database  
User \-\> perform a question about the data from those excels  
System \-\> send the question to the model with: The system prompt, all excel table names and their structure(inside system-prompt), and then the user question.  
System \-\> get the query from the model  
System \-\> send the query to other model to validate the fields and the table, if the query is wrong according to table structure, field names or types, it should rewrite the query in order to fix all inconsistencies from the original query  
System \-\> Performs the query to the database.  
System \-\> sends the query result to the model in order to put the information in something the user can read.  
System \-\> return the final ai message from the user.

Api Interface:

- Upload Documents:  
  - path: /api/documents  
  - type: post  
  - body: list of excel files  
  - returns: 201 \-\> the upload work  
    	  400 \-\> something went wrong  
- Send Message:  
  	path: /api/message  
  	type: post  
  	body: { “message”: “string”}  
  	returns:   
  		200 \-\> {“response”: “string”}

Agent tools:

- make sql query:  
  - description: Makes the sql query from the user query

		arguments: user\_query  
		response: sql query  
 	 

- validate sql query:  
  - description: Validates the structure of the generated sql query against the tables structures and field names from the database

		arguments: generated\_sql\_query  
		response: {“is\_valid”: boolean, “fixed\_sql\_query”: “string” | null}  
Frontend:

The frontend will be two pages: the excel file upload and the chatbot pages.   
It’s going to use frutiger aero uxui for the frontend application. 

Technologies to use: 

- Python: 3.14.4  
- Fast API: 0.136.1  
- React: 19.2.5  
- Langchain: 1.12.7  
- langchain-antropic: 1.4.2

      \-	sass: 1.99.0

