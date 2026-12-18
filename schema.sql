CREATE TABLE IF NOT EXISTS monthly_metrics (
 id INTEGER PRIMARY KEY,
 month TEXT NOT NULL UNIQUE CHECK(length(month)=10 AND substr(month,9,2)='01' AND date(month,'+0 days') IS NOT NULL AND date(month,'+0 days')=month),
 revenue_kopecks INTEGER NOT NULL CHECK(typeof(revenue_kopecks)='integer' AND revenue_kopecks>=0),
 expenses_kopecks INTEGER NOT NULL CHECK(typeof(expenses_kopecks)='integer' AND expenses_kopecks>=0),
 orders INTEGER NOT NULL CHECK(typeof(orders)='integer' AND orders>=0),
 clients INTEGER NOT NULL CHECK(typeof(clients)='integer' AND clients>=0),
 revenue_plan_kopecks INTEGER NOT NULL CHECK(typeof(revenue_plan_kopecks)='integer'),
 profit_plan_kopecks INTEGER NOT NULL CHECK(typeof(profit_plan_kopecks)='integer')
);
