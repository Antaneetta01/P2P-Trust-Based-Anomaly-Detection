# 🔐 P2P Trust-Based Anomaly Detection System

![Python](https://img.shields.io/badge/Python-3.11-blue)
![Status](https://img.shields.io/badge/Status-Completed-success)
![Focus](https://img.shields.io/badge/Focus-Network%20Security-red)
![Type](https://img.shields.io/badge/Type-Research%20Prototype-orange)

---

## 📌 Overview

This project implements a **peer-to-peer (P2P) network** with a **trust-based anomaly detection system** to detect and mitigate **DoS-like flooding attacks**.

Each node independently evaluates peer behavior using a **dynamic trust score** and blocks malicious peers without any central authority.

---

## 🎯 Objectives

- Simulate decentralized P2P communication  
- Detect abnormal message behavior  
- Prevent flooding (DoS-like attacks)  
- Dynamically manage trust scores  
- Visualize system performance  

---

## ⚙️ Key Features

- 🔗 Peer-to-peer communication using TCP sockets  
- 🧠 Dynamic trust scoring system  
- ⚡ Rate-based detection (fast messages)  
- 📊 Volume-based detection (message bursts)  
- 🚫 Automatic blocking of malicious peers  
- 🔁 Rejection tracking for blocked peers  
- 📈 Graph visualization using Matplotlib  
- 📝 Logging system (`log.txt`)  

---

## 🧠 System Design

### Trust Model

- Each peer starts with a trust score of **100**
- Trust decreases when:
  - Messages arrive too quickly  
  - Too many messages in a short time  

Example:

```
100 → 80 → 60 → 40 → BLOCKED
```


---

### 🚨 Blocking Rule

When trust ≤ **40**:

- Peer is **blacklisted**
- Future connections are **rejected**
- System logs:

ATTACK DETECTED -> BLOCKING PEER


---

## 🔍 Detection Mechanism

### 1. Rate-Based Detection

```python
if diff < FAST_THRESHOLD:
    peer_trust[peer] -= 20
```

### 2. Volume-Based Detection

```python
if len(recent_messages[peer]) > MAX_MESSAGES_IN_WINDOW:
    peer_trust[peer] -= 10
```

## 📊 Graph Output

![Graph](graph.png)

### Interpretation

- Processed Messages → legitimate traffic handled  
- Rejected Attempts → malicious traffic blocked  
- Processed messages remain low  
- Rejected attempts increase rapidly 

👉 This confirms successful attack detection and mitigation.

## 🖥️ Terminal Output

![Terminal Output](output.png)

### What this shows

- Message reception  
- Trust reduction  
- Attack detection  
- Peer blocking  
- Rejected connection attempts  

## 📈 Key Results

- Attack detected quickly  
- Trust score dynamically reduced  
- Malicious peer automatically blocked  
- Multiple attack attempts were rejected after the malicious peer was blocked. 
- System remains stable under attack  

## ✅ Requirements

- Python 3.11 or above
- matplotlib

Install dependencies:

```bash
pip install matplotlib
```

## 🚀 How to Run

### 1. Start Node 1

Open the first terminal and run:

```bash
python node.py
```

When prompted, enter:

```text
Enter your port: 5000
Enter peer port 0 if none: 0
```

---

### 2. Start Node 2

Open a second terminal and run:

```bash
python node.py
```

When prompted, enter:

```text
Enter your port: 5001
Enter peer port 0 if none: 5000
```

---

### 3. Send Normal Messages

After both nodes are running, type normal messages in either terminal.

Example:

```text
hi
hello
test message
```

---

### 4. Run Attack Simulation

Open a third terminal and run:

```bash
python attacker.py
```

When prompted, enter:

```text
Enter target port: 5000
```

---

### 5. View Trust Status

In the Node 1 terminal, type:

```text
trust
```

---

### 6. View Graph

In the Node 1 terminal, type:

```text
graph
```

## 📁 Project Structure

```
p2p-trust-project/
├── node.py        # Main P2P node
├── attacker.py    # Attack simulation
├── log.txt        # Logs
├── graph.png      # Graph screenshot
├── output.png     # Terminal screenshot
└── README.md
```

## 🔍 Example Output

```
[TRUST REDUCED] 127.0.0.1 -> 40 (too fast)
⚠️ATTACK DETECTED -> BLOCKING PEER
[BLOCKED] 127.0.0.1
[REJECTED BLOCKED PEER] Total rejected: 1000+
```

## 🎓 Research Relevance

This project demonstrates decentralized trust-based decision making in distributed systems.

It relates to:

- Distributed Systems  
- Network Security  
- Intrusion Detection Systems  
- Blockchain Trust Models   

Similar approaches are used in blockchain systems where nodes rely on reputation instead of central authority.

## ⚠️ Limitations

- Uses localhost (127.0.0.1)  
- IP-based identification is simplistic  
- Basic attack simulation  
- No persistent trust storage  

## 🔮 Future Improvements

- Cryptographic node identities  
- Trust recovery over time  
- Real-time graph visualization  
- Blockchain-based trust sharing  
- Machine learning anomaly detection  

## 👩‍💻 Author

**Antaneetta Libina Mendez**

Research Interest: Distributed Systems and Network Security  
Project Focus: Trust-based anomaly detection in P2P systems  

## ⭐ Support

If you find this project useful, consider giving it a ⭐ on GitHub!

## 📜 License

This project is created for educational and research purposes.  
You may use or modify it with proper credit.