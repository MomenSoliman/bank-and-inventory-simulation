🎲 How do you make decisions when everything is random?

For our DS331 Systems Modeling & Simulation term project at FCAI – Cairo University, we built two simulation models from scratch in Python.

🏦 Problem I – Bank queue
Customers choose between a drive-in teller, an inside teller and customer service.
→ Event-driven simulation to measure waiting times and test whether one extra employee helps.

🚗 Problem II – Car dealer inventory (my part)
A showroom of 5 cars, a warehouse of 10, random daily demand, and random delivery times.
The question: how often should the dealer reorder?

What I built:
• The simulation engine: receiving, selling, reviewing and ordering, day by day
• 30 replications per scenario with 95% confidence intervals
• t-tests to validate demand and lead time against theory
• A comparison of review periods from 1 to 10 days

📊 The result
Reviewing every 3 days never runs out of cars, but loses ~2,850 LE per day.
Reviewing every ~9 days turns it into a ~3,800 LE daily profit.
Ordering too often costs money. Ordering too rarely loses customers.

💡 What I learned
• One simulation run proves nothing; replications and confidence intervals do
• Using the same random numbers for every scenario makes comparisons fair
• A clean design (config, engine, results) makes experiments easy

🔗 Code: [GitHub link]

Proud to have built this with Sara Ibrahim, Rawan Ashraf, Zeyad Mustafa and Gehad Shaban. 🙌

#Simulation #Python #OperationsResearch #InventoryManagement #DataScience #FCAI
