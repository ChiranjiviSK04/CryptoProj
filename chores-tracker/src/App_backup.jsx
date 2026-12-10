
import { useState, useEffect } from "react";
import { motion } from "framer-motion";
import {
  Check, Plus, Trash2, CalendarDays, Flame,
  Target, Clock, ChevronLeft, ChevronRight,
  Sparkles, Circle, LayoutDashboard
} from "lucide-react";
import "./App.css";

const initialTasks = [
  { id: 1, title: "Morning workout", category: "Health", done: false },
  { id: 2, title: "Attend college", category: "Study", done: false },
  { id: 3, title: "Study Python", category: "Learning", done: false },
  { id: 4, title: "Read for 20 minutes", category: "Personal", done: false },
  { id: 5, title: "Plan tomorrow", category: "Personal", done: false },
];

const todayKey = () => {
  const d = new Date();
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
};

const dateKey = (date) =>
  `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, "0")}-${String(date.getDate()).padStart(2, "0")}`;

function App() {
  const [records, setRecords] = useState(() => {
    try {
      return JSON.parse(localStorage.getItem("orbit-chores-records")) || {};
    } catch {
      return {};
    }
  });

  const [selectedDate, setSelectedDate] = useState(todayKey);
  const [newTask, setNewTask] = useState("");
  useEffect(() => {
  const move = (event) => {
    document.documentElement.style.setProperty("--mouse-x", `${event.clientX}px`);
    document.documentElement.style.setProperty("--mouse-y", `${event.clientY}px`);
  };

  window.addEventListener("mousemove", move);
  return () => window.removeEventListener("mousemove", move);
}, []);
  const [category, setCategory] = useState("Personal");

  useEffect(() => {
    localStorage.setItem("orbit-chores-records", JSON.stringify(records));
  }, [records]);

  const tasks = records[selectedDate] ?? initialTasks;
  const completed = tasks.filter((task) => task.done).length;
  const progress = tasks.length
    ? Math.round((completed / tasks.length) * 100)
    : 0;

  const updateTasks = (nextTasks) => {
    setRecords((previous) => ({
      ...previous,
      [selectedDate]: nextTasks,
    }));
  };

  const toggleTask = (id) =>
    updateTasks(tasks.map((task) =>
      task.id === id ? { ...task, done: !task.done } : task
    ));

  const addTask = (event) => {
    event.preventDefault();
    if (!newTask.trim()) return;
    updateTasks([
      ...tasks,
      {
        id: Date.now(),
        title: newTask.trim(),
        category,
        done: false,
      },
    ]);
    setNewTask("");
  };

  const deleteTask = (id) =>
    updateTasks(tasks.filter((task) => task.id !== id));

  const shiftDate = (amount) => {
    const date = new Date(`${selectedDate}T12:00:00`);
    date.setDate(date.getDate() + amount);
    if (dateKey(date) <= todayKey()) setSelectedDate(dateKey(date));
  };

  const prettyDate = new Date(`${selectedDate}T12:00:00`).toLocaleDateString(
    "en-US",
    { weekday: "long", month: "long", day: "numeric", year: "numeric" }
  );

  const days = Array.from({ length: 7 }, (_, i) => {
    const date = new Date(`${todayKey()}T12:00:00`);
    date.setDate(date.getDate() - (6 - i));
    const key = dateKey(date);
    const dayTasks = records[key] ?? (key === todayKey() ? initialTasks : []);
    const done = dayTasks.filter((task) => task.done).length;
    return {
      key,
      label: date.toLocaleDateString("en-US", { weekday: "short" }),
      number: date.getDate(),
      percentage: dayTasks.length ? done / dayTasks.length : 0,
    };
  });

  return (
    <main className="app-shell">
      <div className="cursor-glow" />
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon"><Sparkles size={21} /></div>
          <span>orbit<span className="brand-dot">.</span></span>
        </div>

        <div className="side-label">WORKSPACE</div>
        <div className="nav-item active">
          <LayoutDashboard size={18} /> Dashboard
        </div>
        <div className="side-label history-label">YOUR ROUTINE</div>
        <button
  className="nav-item"
  onClick={() => setSelectedDate(todayKey())}
>
  <CalendarDays size={18} /> Daily planner
</button>
        <div className="nav-item">
          <Target size={18} /> Goals & habits
        </div>

        <div className="sidebar-bottom">
          <div className="avatar">O</div>
          <div>
            <div className="profile-name">My workspace</div>
            <div className="profile-caption">Personal productivity</div>
          </div>
        </div>
      </aside>

      <section className="main-content">
        <header className="topbar">
          <div className="breadcrumb">Workspace <span>/</span> Dashboard</div>
          <div className="live-badge"><span /> YOUR DAILY SPACE</div>
        </header>

        <div className="page-content">
          <motion.div
            className="welcome-row"
            initial={{ opacity: 0, y: 15 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5 }}
          >
            <div>
              <div className="eyebrow"><Sparkles size={14} /> A LITTLE PROGRESS ADDS UP</div>
              <h1>Make today <span>count.</span></h1>
              <p className="subtitle">Small steps. Clear mind. Better days.</p>
            </div>
            <div className="date-picker">
              <button onClick={() => shiftDate(-1)} aria-label="Previous day">
                <ChevronLeft size={17} />
              </button>
              <div className="date-icon"><CalendarDays size={17} /></div>
              <div className="date-text">
                <strong>{selectedDate === todayKey() ? "Today" : prettyDate.split(",")[0]}</strong>
                <span>{prettyDate.split(",").slice(1).join(",").trim()}</span>
              </div>
              <button onClick={() => shiftDate(1)} disabled={selectedDate === todayKey()} aria-label="Next day">
                <ChevronRight size={17} />
              </button>
            </div>
          </motion.div>

          <div className="stats-grid">
            <motion.div className="stat-card progress-card" whileHover={{ y: -3 }}>
              <div className="stat-top"><span>DAILY PROGRESS</span><Target size={17} /></div>
              <div className="progress-info">
                <div><strong>{progress}<small>%</small></strong><p>{completed} of {tasks.length} tasks complete</p></div>
                <div className="progress-ring" style={{ "--progress": `${progress * 3.6}deg` }}>
                  <div>{progress}%</div>
                </div>
              </div>
              <div className="progress-track"><div style={{ width: `${progress}%` }} /></div>
            </motion.div>

            <motion.div className="stat-card" whileHover={{ y: -3 }}>
              <div className="stat-top"><span>TASKS REMAINING</span><Clock size={17} /></div>
              <div className="stat-number">{tasks.length - completed}<span> tasks</span></div>
              <p className="stat-caption">One at a time. You've got this.</p>
              <div className="mini-bars"><i /><i /><i /><i /><i /><i /><i /></div>
            </motion.div>

            <motion.div className="stat-card" whileHover={{ y: -3 }}>
              <div className="stat-top"><span>COMPLETED TODAY</span><Flame size={17} /></div>
              <div className="stat-number">{completed}<span> done</span></div>
              <p className="stat-caption">Every tick is a little win.</p>
              <div className="success-label"><Check size={13} /> Keep the momentum</div>
            </motion.div>
          </div>

          <div className="content-grid">
            <motion.section
              className="panel task-panel"
              initial={{ opacity: 0, y: 15 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.1 }}
            >
              <div className="panel-header">
                <div>
                  <h2>Your daily chores</h2>
                  <p>A clear list makes a clearer mind.</p>
                </div>
                <span className="task-count">{completed}/{tasks.length}</span>
              </div>

              <form className="add-task-form" onSubmit={addTask}>
                <Plus size={19} />
                <input
                  value={newTask}
                  onChange={(event) => setNewTask(event.target.value)}
                  placeholder="Add a new task..."
                  aria-label="New task"
                />
                <select value={category} onChange={(event) => setCategory(event.target.value)} aria-label="Task category">
                  <option>Personal</option>
                  <option>Health</option>
                  <option>Study</option>
                  <option>Learning</option>
                  <option>Work</option>
                </select>
                <button type="submit" disabled={!newTask.trim()}>Add</button>
              </form>

              <div className="task-list">
                {tasks.length === 0 ? (
                  <div className="empty-state">
                    <Sparkles size={25} />
                    <strong>A fresh start.</strong>
                    <span>Add a task above to get going.</span>
                  </div>
                ) : tasks.map((task, index) => (
                  <motion.div
                    key={task.id}
                    className={`task-row ${task.done ? "task-done" : ""}`}
                    layout
                    initial={{ opacity: 0, x: -8 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ delay: index * 0.035 }}
                  >
                    <button className="check-button" onClick={() => toggleTask(task.id)} aria-label={task.done ? "Mark incomplete" : "Complete task"}>
                      {task.done ? <Check size={15} /> : <Circle size={18} />}
                    </button>
                    <div className="task-copy">
                      <span className="task-title">{task.title}</span>
                      <span className="task-category">{task.category}</span>
                    </div>
                    <button className="delete-button" onClick={() => deleteTask(task.id)} aria-label="Delete task">
                      <Trash2 size={16} />
                    </button>
                  </motion.div>
                ))}
              </div>

              <div className="panel-footer">
                <span><Sparkles size={14} /> Progress, not perfection.</span>
                <button onClick={() => setSelectedDate(todayKey())} disabled={selectedDate === todayKey()}>Back to today</button>
              </div>
            </motion.section>

            <div className="right-column">
              <motion.section className="panel week-panel" initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: 0.2 }}>
                <div className="panel-header">
                  <div><h2>Your week</h2><p>A little look back.</p></div>
                  <button
  className="calendar-button"
  onClick={() => {
    const input = document.getElementById("history-calendar");
    input?.showPicker();
  }}
  aria-label="Open calendar"
>
  <CalendarDays size={18} className="muted-icon" />
</button>

<input
  id="history-calendar"
  type="date"
  max={todayKey()}
  value={selectedDate}
  onChange={(e) => setSelectedDate(e.target.value)}
  style={{
    position: "absolute",
    width: 1,
    height: 1,
    opacity: 0,
    pointerEvents: "none"
  }}
/>
                </div>
                <div className="week-grid">
                  {days.map((day) => (
                    <button className={`week-day ${day.key === selectedDate ? "selected" : ""}`} key={day.key} onClick={() => setSelectedDate(day.key)}>
                      <span>{day.label}</span>
                      <div className="day-dot" style={{ opacity: 0.2 + day.percentage * 0.8 }}><span>{day.number}</span></div>
                      <i style={{ transform: `scaleX(${day.percentage})` }} />
                    </button>
                  ))}
                </div>
                <p className="week-caption">Select a date to review its saved tasks.</p>
              </motion.section>

              <motion.section className="quote-card" whileHover={{ scale: 1.01 }}>
                <div className="quote-spark"><Sparkles size={18} /></div>
                <span className="quote-label">A THOUGHT FOR TODAY</span>
                <blockquote>“You don't have to see the whole staircase, just take the first step.”</blockquote>
                <div className="quote-line" />
                <span className="quote-author">ONE STEP AT A TIME</span>
              </motion.section>

              <div className="privacy-note"><Check size={15} /><span>Your tasks are saved on this browser automatically.</span></div>
            </div>
          </div>
        </div>
      </section>
    </main>
  );
}

export default App;
