# Quickstart Validation Guide: Agent Playground

**Date**: 2026-06-23
**Purpose**: Runnable scenarios to validate the feature works end-to-end.

## Prerequisites

- Python 3.12+
- Node.js 20+ and npm
- Git

## Setup

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend runs on `http://localhost:3000`, backend on `http://localhost:8000`.

## Validation Scenarios

### Scenario 1: Agent Registration (US-01)

**Goal**: Register an agent by providing a .py file path.

1. Create a test agent file at a known path, e.g. `~/test_agent.py`:
   ```python
   def greet(name: str, age: int, active: bool = True) -> str:
       if active:
           return f"Hello {name}, you are {age} years old!"
       return f"Goodbye {name}"
   ```

2. Open `http://localhost:3000` and click "Novo Agente"

3. Enter agent name: "Test Greeter"

4. Enter file path: full path to `test_agent.py`

5. **Expected**: System displays detected parameters:
   - `name` (str, no default)
   - `age` (int, no default)
   - `active` (bool, default: True)

6. Confirm registration

7. **Expected**: Redirected to agent detail page with stored code visible

**CLI equivalent**:
```bash
python -m app.cli register --name "Test Greeter" --file ~/test_agent.py
```

### Scenario 2: CSV Upload and Validation (US-02)

**Goal**: Upload a valid CSV and see preview.

1. Create `test_data.csv`:
   ```csv
   name,age,active
   Alice,30,true
   Bob,25,false
   Carol,35,true
   Dave,28,true
   Eve,22,false
   ```

2. On the agent detail page, upload `test_data.csv`

3. **Expected**: Preview of first 5 rows displayed, validation status "valid"

**Negative test**: Upload a CSV with wrong columns (`nome,idade`).
**Expected**: Red highlight on missing columns, suggested correct header.

### Scenario 3: Execute by Row (US-03)

**Goal**: Execute agent with a specific CSV row.

1. On the agent detail page, enter row number: `1`

2. Click "Executar"

3. **Expected**:
   - Status transitions: pending → running → completed
   - stdout: (empty or agent print output)
   - Return value: `"Hello Alice, you are 30 years old!"`
   - Exit code: 0
   - Duration displayed

4. Try row `2` (Bob, active=false)

5. **Expected**: Return value: `"Goodbye Bob"`

**CLI equivalent**:
```bash
python -m app.cli execute --agent-id <uuid> --row 1
```

### Scenario 4: Timeout Enforcement

**Goal**: Verify 60s timeout works.

1. Create a slow agent `slow_agent.py`:
   ```python
   import time
   def slow_task(seconds: int) -> str:
       time.sleep(seconds)
       return "done"
   ```

2. Register agent, upload CSV with `seconds\n120`

3. Execute row 1

4. **Expected**: After 60 seconds, status changes to `timeout` with
   appropriate error message

### Scenario 5: Execution History (US-04)

**Goal**: Verify history is recorded and filterable.

1. Execute the test agent 3+ times with different rows

2. Navigate to history page

3. **Expected**: All executions listed in reverse chronological order

4. Expand one execution to see full output

5. Filter by status "completed"

6. **Expected**: Only completed executions shown

### Scenario 6: Agent Management (US-05)

**Goal**: Edit, update, and delete agents.

1. From dashboard, verify both agents are listed

2. Edit "Test Greeter" name to "Greeter v2"

3. **Expected**: Name updated immediately

4. Update the agent's file path to a modified version of the .py file

5. **Expected**: Parameters re-parsed, CSV re-validated

6. Verify previous execution history is preserved

7. Delete the slow agent

8. **Expected**: Agent removed from dashboard, history deleted

### Scenario 7: Error Handling

**Goal**: Verify error states are handled gracefully.

1. Register agent with invalid path → error message
2. Register agent with .txt file → error message
3. Register agent with syntax-error .py → error with line number
4. Upload CSV > 10MB → rejection message
5. Execute with invalid row number → error message
6. Attempt execution while another is running → blocked (409)

## Success Criteria Verification

| Criterion | How to verify |
|-----------|---------------|
| SC-001 | Time the registration flow end-to-end (<2 min) |
| SC-002 | Register agents with all 4 native types, verify 100% detection |
| SC-003 | Time CSV upload + validation feedback (<5s) |
| SC-004 | Time execution trigger to result display (<5s excl. agent time) |
| SC-005 | Use slow_agent test, confirm timeout at 60s |
| SC-006 | Restart backend, verify history persists |
| SC-007 | Test on 1920x1080 and tablet viewport |
| SC-008 | Verify agent cannot read files outside temp directory |
