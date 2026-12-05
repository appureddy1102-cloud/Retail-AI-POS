\# 🛒 Retail AI POS System

\### Smart Retail Management \& Point of Sale Application



A Python-based Retail Point of Sale (POS) application designed to simplify retail operations through sales processing, inventory monitoring, business analytics and market basket analysis.



Built using \*\*Python, Streamlit, SQLite and Data Analytics libraries\*\*, this project demonstrates how technology can support everyday retail management.



\---



\## 📌 Project Overview



The Retail AI POS System is a web-based retail management application that brings essential retail operations into one platform.



It provides an interactive dashboard, point-of-sale billing, inventory tracking, transaction monitoring, promotion analysis and product association analysis using the FP-Growth algorithm.



The application uses synthetic retail datasets for demonstration and testing.



\## ✨ Key Features



\### 1. 📊 Interactive Dashboard

\- Sales and revenue summaries

\- Transaction statistics

\- Average order value

\- Store performance overview

\- Daily sales analysis



\### 2. 🧾 POS Billing System

\- Product selection and shopping cart

\- Quantity and price calculation

\- Multiple payment method support

\- Transaction processing

\- Digital receipt generation



\### 3. 📦 Inventory Management

\- Stock quantity monitoring

\- Reserved and available stock tracking

\- Low-stock identification

\- Store-wise inventory overview



\### 4. 🛍️ Product Management

\- Product information

\- Product pricing

\- Category-based product organization



\### 5. 🎯 Promotion Management

\- Promotion status analysis

\- Active, upcoming and expired promotion categories

\- Discount information



\### 6. 🧠 Market Basket Analysis

\- FP-Growth frequent itemset mining

\- Association rule generation

\- Product combination analysis

\- Support, confidence and lift metrics



\### 7. 📈 Analytics \& Reports

\- Retail performance analysis

\- Business data summaries

\- Tabular reports

\- CSV data exports where supported



\### 8. 👥 Retail Operations

\- Customer information

\- Cashier records

\- Store and terminal information

\- Transaction history



\---



\## 🛠️ Technology Stack



| Technology | Purpose |

|---|---|

| Python | Core programming language |

| Streamlit | Interactive web application |

| SQLite | Database management |

| Pandas | Data processing and analysis |

| NumPy | Numerical operations |

| Mlxtend | FP-Growth and association rules |

| Matplotlib | Data visualization |

| SQL | Database queries |



\---



\## 🏗️ Project Architecture



```text

Retail\_AI\_POS/

│

├── app.py

├── app\_backup.py

├── requirements.txt

├── README.md

│

├── generate\_data.py

├── generate\_basket\_data.py

├── create\_database.py

├── optimize\_database.py

├── check\_stock.py

│

├── data/

│   ├── categories.csv

│   ├── customers.csv

│   ├── inventory.csv

│   ├── products.csv

│   ├── promotions.csv

│   ├── stores.csv

│   ├── suppliers.csv

│   ├── terminals.csv

│   ├── transactions.csv

│   └── transaction\_items.csv

│

├── basket\_analysis\_data.csv

├── frequent\_itemsets.csv

└── association\_rules.csv

```



\---



\## ⚙️ Installation \& Setup



\### Prerequisites

\- Python 3.10 or later

\- Git

\- Windows, macOS or Linux



\### Step 1: Clone the Repository



```bash

git clone https://github.com/appureddy1102-cloud/Retail-AI-POS.git

```



\### Step 2: Open the Project Directory



```bash

cd Retail-AI-POS

```



\### Step 3: Create a Virtual Environment



```bash

python -m venv venv

```



Activate it on Windows:



```powershell

venv\\Scripts\\activate

```



\### Step 4: Install Dependencies



```bash

python -m pip install -r requirements.txt

```



\### Step 5: Run the Application



```bash

python -m streamlit run app.py

```



\### Step 6: Open the Application



Open the local Streamlit URL displayed in your terminal, usually:



```text

http://localhost:8501

```



\---



\## 📊 Dataset Information



This project uses synthetic retail data to demonstrate retail operations and analytical functionality.



The generated datasets cover:



\- Products and categories

\- Customers

\- Stores and terminals

\- Transactions and transaction items

\- Inventory

\- Promotions

\- Returns

\- Loyalty events

\- Suppliers



A separate basket analysis dataset is used to demonstrate frequent itemset mining and association rule generation.



\*\*Note:\*\* The datasets are synthetic demonstration data and do not represent real customers or actual retail purchases.



\---



\## 🧠 Analytical Method



\### FP-Growth Algorithm



The FP-Growth algorithm is used for Market Basket Analysis to identify frequently purchased product combinations.



The analysis generates:



\- Frequent itemsets

\- Association rules

\- Support

\- Confidence

\- Lift



These metrics help demonstrate relationships between products and potential cross-selling opportunities.



\---



\## 🎯 Project Objectives



1\. Develop an interactive retail POS application.

2\. Simplify sales and billing operations.

3\. Monitor inventory across retail stores.

4\. Analyze transaction and sales information.

5\. Identify product associations using data mining.

6\. Present retail information through dashboards and reports.



\---



\## 🚀 Future Enhancements



\- Machine learning-based sales forecasting

\- Intelligent inventory demand prediction

\- Advanced customer segmentation

\- Personalized product recommendations

\- Automated reorder suggestions

\- Cloud database integration

\- Role-based authentication

\- Deployment to a cloud platform



\---



\## 👩‍💻 Developer



\*\*Appu Reddy\*\*



GitHub: https://github.com/appureddy1102-cloud



Project: Retail AI POS System



\---



\## 📄 License



This project is available for educational and portfolio demonstration purposes. A formal open-source license can be added separately.



\---## 📸 Application Screenshots

### Dashboard
![Dashboard](screenshots/dashboard.webp)

### POS Terminal
![POS Terminal](screenshots/pos-terminal.webp)

### Inventory
![Inventory](screenshots/inventory.webp)

### Basket Analysis
![Basket Analysis](screenshots/basket-analysis.webp)

### Analytics
![Analytics](screenshots/analytics.webp)
   ## 📸 Application Screenshots

The following screenshots demonstrate the main modules and interface of the Retail AI POS application.

### 1. Dashboard
![Dashboard](screenshots/dashboard.webp)

### 2. POS Terminal
![POS Terminal](screenshots/pos-terminal.webp)

### 3. Transactions
![Transactions](screenshots/transactions.webp)

### 4. Products
![Products](screenshots/products.webp)

### 5. Inventory Management
![Inventory](screenshots/inventory.webp)

### 6. Promotions
![Promotions](screenshots/promotions.webp)

### 7. Basket Analysis
![Basket Analysis](screenshots/basket-analysis.webp)

### 8. Customer Management
![Customers](screenshots/customers.webp)

### 9. Cashier Management
![Cashiers](screenshots/cashiers.webp)

### 10. Store Management
![Stores](screenshots/stores.webp)

### 11. Analytics
![Analytics](screenshots/analytics.webp)

### 12. Reports
![Reports](screenshots/reports.webp) 

⭐ If you find this project interesting, consider starring the repository!

