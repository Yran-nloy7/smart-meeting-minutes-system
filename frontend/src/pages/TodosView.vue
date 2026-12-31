<script setup lang="ts">
import { computed, onMounted, ref } from "vue";
import { api, formatDay } from "../api";
import type { Todo } from "../types";

const todos = ref<Todo[]>([]);
const title = ref("");
const error = ref("");
const filter = ref<"open" | "done" | "all">("open");

const visible = computed(() => {
  if (filter.value === "open") return todos.value.filter((item) => !item.done);
  if (filter.value === "done") return todos.value.filter((item) => item.done);
  return todos.value;
});

async function load() {
  error.value = "";
  try {
    todos.value = await api.listTodos();
  } catch (err) {
    error.value = err instanceof Error ? err.message : "无法读取待办";
  }
}

async function addTodo() {
  const next = title.value.trim();
  if (!next) {
    error.value = "先写一件要做的事";
    return;
  }
  try {
    await api.createTodo(next);
    title.value = "";
    await load();
  } catch (err) {
    error.value = err instanceof Error ? err.message : "待办添加失败";
  }
}

async function toggleTodo(todo: Todo) {
  await api.updateTodo(todo.id, { done: !todo.done });
  await load();
}

async function removeTodo(id: number) {
  await api.deleteTodo(id);
  await load();
}

onMounted(load);
</script>

<template>
  <main class="page">
    <h1 class="hello">待办清单</h1>
    <p class="hello-sub">把今天要推进的事放在这里。完成后点一下圆点即可。</p>

    <section class="cream">
      <h2>新增待办</h2>
      <p>先记下来，开会前后都能接着做。</p>
      <form class="field" @submit.prevent="addTodo">
        <input v-model="title" type="text" maxlength="200" placeholder="例如：把会议纪要发给导师" />
        <button class="btn" type="submit">加入待办</button>
      </form>
    </section>

    <p v-if="error" class="error">{{ error }}</p>

    <section class="section">
      <div class="section-head">
        <h2 class="section-title">清单</h2>
        <span>{{ visible.length }} 件</span>
      </div>
      <div class="chips">
        <button class="chip" type="button" @click="filter = 'open'"><i>未</i><span>未完成</span></button>
        <button class="chip" type="button" @click="filter = 'done'"><i>完</i><span>已完成</span></button>
        <button class="chip" type="button" @click="filter = 'all'"><i>全</i><span>全部</span></button>
      </div>
      <div class="list">
        <p v-if="!visible.length" class="empty">这一栏还是空的。</p>
        <article v-for="todo in visible" :key="todo.id" class="todo" :class="{ done: todo.done }">
          <button class="todo-check" type="button" @click="toggleTodo(todo)">{{ todo.done ? "✓" : "○" }}</button>
          <div>
            <div class="todo-title">{{ todo.title }}</div>
            <div class="todo-sub">{{ formatDay(todo.created_at) }}</div>
          </div>
          <button class="icon-btn" type="button" @click="removeTodo(todo.id)">删</button>
        </article>
      </div>
    </section>
  </main>
</template>
