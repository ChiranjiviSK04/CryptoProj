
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
  { id: 6, title: "Creatine", category: "Health", type: "checkbox", done: false },
  { id: 7, title: "Cal and pro", category: "Personal", type: "text", done: false, value: "" },
  { id: 8, title: "Study", category: "Learning", type: "text", done: false, value: "" },
];

const migrateSavedTasks = (savedRecords) => {
  const additions = [
    { title: "Creatine", category: "Health", type: "checkbox", done: false },
    { title: "Cal and pro", category: "Personal", type: "text", done: false, value: "" },
    { title: "Study", category: "Learning", type: "text", done: false, value: "" },
  ];

  return Object.fromEntries(Object.entries(savedRecords).map(([date, savedTasks]) => {
    const tasks = (Array.isArray(savedTasks) ? savedTasks : []).filter((task) =>
      !["study python", "plan tomorrow", "plan tmrw", "read for 20 minutes", "read for 20 min"].includes(task.title?.trim().toLowerCase())
    );

    additions.forEach((addition, index) => {
      const existing = tasks.find((task) => task.title?.trim().toLowerCase() === addition.title.toLowerCase());
      if (existing) {
        Object.assign(existing, addition, { id: existing.id, done: existing.done, value: existing.value ?? addition.value });
      } else {
        tasks.push({ ...addition, id: `routine-${index}` });
      }
    });

    return [date, tasks];
  }));
};

const todayKey = () => {
  const d = new Date();
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
};

const dateKey = (date) =>
  `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, "0")}-${String(date.getDate()).padStart(2, "0")}`;

function App() {
  const [records, setRecords] = useState(() => {
    try {
      const saved = JSON.parse(localStorage.getItem("orbit-chores-records")) || {};
      if (localStorage.getItem("orbit-chores-task-migration-v2") === "done") return saved;
      return migrateSavedTasks(saved);
    } catch {
      return {};
    }
  });

  const [selectedDate, setSelectedDate] = useState(todayKey);
  const [newTask, setNewTask] = useState("");
  const [taskType, setTaskType] = useState("checkbox");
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
    localStorage.setItem("orbit-chores-task-migration-v2", "done");
  }, [records]);


  // Show starter chores only on today when no record has been created yet.
  // Past dates with no saved record stay empty instead of showing fake history.
  const tasks = records[selectedDate] ?? (selectedDate === todayKey() ? initialTasks : []);
  const isTaskComplete = (task) => task.type === "text"
    ? Boolean(task.value?.trim())
    : Boolean(task.done);
  const completed = tasks.filter(isTaskComplete).length;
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
      task.id === id && task.type !== "text" ? { ...task, done: !task.done } : task
    ));

  const updateTextTask = (id, value) =>
    updateTasks(tasks.map((task) =>
      task.id === id ? { ...task, value } : task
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
        type: taskType,
        done: false,
        value: "",
      },
    ]);
    setNewTask("");
    setTaskType("checkbox");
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
    const done = dayTasks.filter((task) => task.type === "text"
      ? Boolean(task.value?.trim())
      : Boolean(task.done)).length;
    return {
      key,
      label: date.toLocaleDateString("en-US", { weekday: "short" }),
      number: date.getDate(),
      percentage: dayTasks.length ? done / dayTasks.length : 0,
    };
  });

  // Statistics for the last 7 days
  const getTasksForDate = (key) =>
    records[key] ?? (key === todayKey() ? initialTasks : []);

  const getDayStats = (key) => {
    const dayTasks = getTasksForDate(key);
    const doneCount = dayTasks.filter(isTaskComplete).length;

    return {
      key,
      total: dayTasks.length,
      done: doneCount,
      percentage: dayTasks.length
        ? Math.round((doneCount / dayTasks.length) * 100)
        : 0,
      fullyComplete:
        dayTasks.length > 0 && doneCount === dayTasks.length,
    };
  };

  const chartDays = Array.from({ length: 7 }, (_, i) => {
    const date = new Date(`${todayKey()}T12:00:00`);
    date.setDate(date.getDate() - (6 - i));

    const key = dateKey(date);

    return {
      ...getDayStats(key),
      label: date.toLocaleDateString("en-US", {
        weekday: "short",
      }),
      number: date.getDate(),
    };
  });

  const recordedDays = chartDays.filter((day) => day.total > 0);

  const weeklyAverage = recordedDays.length
    ? Math.round(
        recordedDays.reduce((sum, day) => sum + day.percentage, 0) /
          recordedDays.length
      )
    : 0;

  const weeklyCompletedTasks = chartDays.reduce(
    (sum, day) => sum + day.done,
    0
  );

  // Compare this week with the previous 7 days
  const previousWeekDays = Array.from({ length: 7 }, (_, i) => {
    const date = new Date(`${todayKey()}T12:00:00`);
    date.setDate(date.getDate() - (13 - i));

    const key = dateKey(date);
    return getDayStats(key);
  });

  const previousWeekCompletedTasks = previousWeekDays.reduce(
    (sum, day) => sum + day.done,
    0
  );

  const weeklyChange = weeklyCompletedTasks - previousWeekCompletedTasks;

  const weeklyChangeLabel =
    weeklyChange > 0
      ? `+${weeklyChange} tasks`
      : weeklyChange < 0
        ? `${weeklyChange} tasks`
        : "No change";


  const bestDay =
    recordedDays.length > 0
      ? [...recordedDays].sort(
          (a, b) => b.percentage - a.percentage
        )[0]
      : null;

  // Count consecutive fully completed days.
  // If today is unfinished, check yesterday first.
  let streak = 0;
  const streakDate = new Date(`${todayKey()}T12:00:00`);

  if (!getDayStats(todayKey()).fullyComplete) {
    streakDate.setDate(streakDate.getDate() - 1);
  }

  for (let i = 0; i < 3660; i++) {
    const key = dateKey(streakDate);

    if (!getDayStats(key).fullyComplete) break;

    streak++;
    streakDate.setDate(streakDate.getDate() - 1);
  }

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

      {/* Orbit analytics */}
      <div className="analytics-grid">
        <motion.div
          className="analytics-card streak-card"
          whileHover={{ y: -4 }}
        >
          <span className="analytics-icon">🔥</span>
          <p className="analytics-label">CURRENT STREAK</p>
          <div className="analytics-value">
            {streak} <span>days</span>
          </div>
          <p className="analytics-note">
            {streak > 0
              ? "Keep the momentum going!"
              : "Complete all chores to start a streak."}
          </p>
        </motion.div>

        <motion.div
          className="analytics-card"
          whileHover={{ y: -4 }}
        >
          <span className="analytics-icon">📈</span>
          <p className="analytics-label">WEEKLY AVERAGE</p>
          <div className="analytics-value">{weeklyAverage}%</div>
          <p className="analytics-note">Average daily completion</p>
        </motion.div>

        <motion.div
          className="analytics-card"
          whileHover={{ y: -4 }}
        >
          <span className="analytics-icon">✓</span>
          <p className="analytics-label">TASKS COMPLETED</p>
          <div className="analytics-value">{weeklyCompletedTasks}</div>
          <p className="analytics-note">Over the last 7 days</p>
        </motion.div>

        <motion.div
          className="analytics-card"
          whileHover={{ y: -4 }}
        >
          <span className="analytics-icon">🏆</span>
          <p className="analytics-label">BEST DAY</p>
          <div className="analytics-value best-day-value">
            {bestDay ? `${bestDay.percentage}%` : "—"}
          </div>
          <p className="analytics-note">
            {bestDay ? bestDay.label : "Complete some chores first"}
          </p>
        </motion.div>

        <motion.div
          className="analytics-card"
          whileHover={{ y: -4 }}
        >
          <span className="analytics-icon">📊</span>
          <p className="analytics-label">WEEKLY COMPARISON</p>
          <div className="analytics-value">
            {weeklyChange > 0 ? "+" : ""}
            {weeklyChange}
          </div>
          <p className="analytics-note">
            {weeklyChange > 0
              ? "More tasks than the previous week!"
              : weeklyChange < 0
                ? "Fewer tasks than the previous week."
                : "Same number as the previous week."}
          </p>
          <p className="analytics-note">
            Previous week: {previousWeekCompletedTasks} tasks
          </p>
        </motion.div>


        <motion.section
          className="panel analytics-chart-panel"
          initial={{ opacity: 0, y: 12 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.4 }}
        >
          <div className="panel-heading">
            <div>
              <h2>Weekly activity</h2>
              <p>Your progress over the last 7 days</p>
            </div>
            <span className="chart-badge">THIS WEEK</span>
          </div>

          <div className="weekly-chart">
            {chartDays.map((day) => (
              <button
  className={`chart-day ${selectedDate === day.key ? "chart-day-selected" : ""}`}
  key={day.key}
  type="button"
  onClick={() => setSelectedDate(day.key)}
  aria-label={`View chores for ${day.label}, ${day.number}`}
>
                <span className="chart-percent">
                  {day.total > 0 ? `${day.percentage}%` : "—"}
                </span>

                <div className="chart-bar-track">
                  <motion.div
                    className="chart-bar"
                    initial={{ height: 0 }}
                    animate={{
                      height: `${day.percentage}%`,
                    }}
                    transition={{ duration: 0.6, ease: "easeOut" }}
                  />
                </div>

                <span className="chart-day-label">{day.label}</span>
                <span className="chart-date-label">{day.number}</span>
              </button>
            ))}
          </div>

          <div className="chart-footer">
            <span>
              <span className="chart-dot" /> Completion rate
            </span>
            <strong>{weeklyCompletedTasks} tasks completed</strong>
          </div>
        </motion.section>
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
                <select value={taskType} onChange={(event) => setTaskType(event.target.value)} aria-label="Task input type">
                  <option value="checkbox">Checkbox</option>
                  <option value="text">Text input</option>
                </select>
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
                    className={`task-row ${isTaskComplete(task) ? "task-done" : ""} ${task.type === "text" ? "text-task-row" : ""}`}
                    layout
                    initial={{ opacity: 0, x: -8 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ delay: index * 0.035 }}
                  >
                    {task.type !== "text" && (
                      <button
                        className="check-button"
                        onClick={() => toggleTask(task.id)}
                        aria-label={task.done ? "Mark incomplete" : "Complete task"}
                        type="button"
                      >
                        {task.done ? <Check size={15} /> : <Circle size={18} />}
                      </button>
                    )}
                    <div className="task-copy">
                      <span className="task-title">{task.title}</span>
                      <span className="task-category">{task.category} · {task.type === "text" ? "Text response" : "Checkbox"}</span>
                      {task.type === "text" && (
                        <input
                          className="task-response-input"
                          type="text"
                          value={task.value ?? ""}
                          onChange={(event) => updateTextTask(task.id, event.target.value)}
                          placeholder="Write your answer..."
                          aria-label={`Response for ${task.title}`}
                        />
                      )}
                    </div>
                    <button className="delete-button" onClick={() => deleteTask(task.id)} aria-label="Delete task" type="button">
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
