# 🧠 MapReduce Word Count

This project is a web-based implementation of a **MapReduce-style Word Count system**, built using **Python**, **Flask**, and **multiprocessing**. It demonstrates the core concepts of **parallel and distributed computing** through two different processing models.

---

## 🚀 Project Features

✅ Upload a `.txt` file through a web interface  
✅ Choose between two processing modes:
- **In-Memory Parallel Processing** (using `multiprocessing`)
- **File-Based Distributed Simulation** (simulates Hadoop-style workers)

✅ View word frequency results sorted by count  
✅ Displays performance stats: workers used, processing time, unique words  
✅ Responsive frontend using HTML, CSS, and JavaScript

---

## ⚙️ Technologies Used

- Python 3
- Flask
- multiprocessing
- HTML, CSS, JavaScript
- tempfile, shutil, collections

---

## 🧮 Systems Implemented

### 🟢 In-Memory Parallel Processing
- Uses Python’s `multiprocessing.Pool` to parallelize the task
- The input file is split into chunks of lines and processed concurrently

### 🟠 File-Based Distributed Simulation
- Simulates distributed computing (like Hadoop)
- Chunks are saved to disk and processed by separate worker processes
- Each worker communicates only via filesystem (no shared memory)

---

## 🛠️ How to Run

1. Clone the repository:
```bash
git clone https://github.com/areena19/MapReduce-Word-Count.git
cd MapReduce-Word-Count
```

2. (Optional) Create and activate a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install flask
```

4. Run the application:
```bash
python app.py
```

5. Open your browser and go to:
```
http://127.0.0.1:5000/
```

## 📚 Learning Outcomes

- Practical experience with **MapReduce**
- Real use of **parallel computing** in Python
- Simulated **distributed system design**
- Building a functional **web-based UI for backend logic**

---

## 🙋‍♀️ Author

**Areena**  
*Computer Science Student | Interested in Systems, Backend & Cloud Computing*  
🔗 [GitHub](https://github.com/areena19)

---

## 📅 Last Updated

August 05, 2025

---
