# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1.We have divided it in this many parts for our better understanding about what we are doing , we have done the api calling to gemini in module 1 and in module 2 we have done the handbook rule thing , so the chatbot can answer the quetion based on the rules of the model.
2.We know the degree of correctness of the AI's answer by checking the rule used from the handbook , if the handbook rule contrast the answer of the agent , then it's a wrong answer.
3.
4.When the models api fails , it do the exponentiation rule , it waits and send reply for certain number of time , then  it tells the user about the unavailability of the model.
5.Data going to the model is the raw data only , and about the rules of the handbook , we dont give the password and the api key's to it
6.It relies on the vector database because it understand the uncertain data too , unlike the traaditional database that requires exact correct data
7.Cost of one answer depends on the amount of the load it gives to the model , higher the load , higher is the use of the token and higher is the cost.
8.

1.We have divided it in this many parts for our better understanding about what we are doing , we have done the api calling to gemini in module 1 and in module 2 we have done the handbook rule thing , so the chatbot can answer the quetion based on the rules of the model.
2.We know the degree of correctness of the AI's answer by checking the rule used from the handbook , if the handbook rule contrast the answer of the agent , then it's a wrong answer.
3.The agent is not allowed to take the input as of the exployee id as there is the risk of the prompt injection.

4.When the models api fails , it do the exponentiation rule , it waits and send reply for certain number of time , then  it tells the user about the unavailability of the model.
5.Data going to the model is the raw data only , and about the rules of the handbook , we dont give the password and the api key's to it
6.It relies on the vector database because it understand the uncertain data too , unlike the traaditional database that requires exact correct data
7.Cost of one answer depends on the amount of the load it gives to the model , higher the load , higher is the use of the token and higher is the cost.