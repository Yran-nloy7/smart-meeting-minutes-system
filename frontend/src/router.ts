import { createRouter, createWebHistory } from "vue-router";
import StartView from "./pages/StartView.vue";
import DeskView from "./pages/DeskView.vue";

export const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: "/", component: StartView },
    { path: "/today", component: DeskView },
    { path: "/todos", redirect: "/today?step=2" },
    { path: "/meetings", redirect: "/today?step=1" },
    { path: "/minutes", redirect: "/today?step=3" },
    { path: "/settings", redirect: "/today?step=4" },
    {
      path: "/meetings/:id/live",
      redirect: (to) => ({ path: "/today", query: { step: "1", live: String(to.params.id) } }),
    },
    {
      path: "/meetings/:id",
      redirect: (to) => ({ path: "/today", query: { step: "3", meeting: String(to.params.id) } }),
    },
  ],
});
