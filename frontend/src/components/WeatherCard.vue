<script setup lang="ts">
import { onMounted, ref } from "vue";

type WeatherNow = {
  temperature: number;
  humidity: number;
  label: string;
};

const city = ref(localStorage.getItem("desk-weather-city") || "北京");
const draft = ref(city.value);
const weather = ref<WeatherNow | null>(null);
const error = ref("");
const loading = ref(false);
const editing = ref(false);

function weatherLabel(code: number): string {
  if (code === 0) return "晴";
  if (code <= 3) return "多云";
  if (code <= 48) return "雾";
  if (code <= 67) return "雨";
  if (code <= 77) return "雪";
  if (code <= 82) return "阵雨";
  return "阴";
}

async function loadWeather() {
  loading.value = true;
  error.value = "";
  try {
    const geo = await fetch(
      `https://geocoding-api.open-meteo.com/v1/search?name=${encodeURIComponent(city.value)}&count=1&language=zh`,
    );
    const geoData = (await geo.json()) as { results?: { latitude: number; longitude: number; name: string }[] };
    const place = geoData.results?.[0];
    if (!place) throw new Error("没有找到这个城市");
    const forecast = await fetch(
      `https://api.open-meteo.com/v1/forecast?latitude=${place.latitude}&longitude=${place.longitude}&current=temperature_2m,relative_humidity_2m,weather_code`,
    );
    const data = (await forecast.json()) as {
      current?: { temperature_2m: number; relative_humidity_2m: number; weather_code: number };
    };
    if (!data.current) throw new Error("天气暂时读不到");
    weather.value = {
      temperature: Math.round(data.current.temperature_2m),
      humidity: Math.round(data.current.relative_humidity_2m),
      label: weatherLabel(data.current.weather_code),
    };
    city.value = place.name;
    draft.value = place.name;
    localStorage.setItem("desk-weather-city", place.name);
  } catch (err) {
    error.value = err instanceof Error ? err.message : "天气读取失败";
  } finally {
    loading.value = false;
  }
}

function saveCity() {
  const next = draft.value.trim();
  if (!next) return;
  city.value = next;
  editing.value = false;
  void loadWeather();
}

onMounted(loadWeather);
</script>

<template>
  <article class="bento-card bento-glow weather-card tone-weather">
    <svg class="bento-waves" viewBox="0 0 240 120" aria-hidden="true">
      <path d="M0 42 C 40 18, 80 58, 120 34 C 160 12, 200 48, 240 28 L240 0 L0 0 Z" />
      <path d="M0 68 C 50 40, 90 82, 140 56 C 180 36, 210 70, 240 50 L240 0 L0 0 Z" />
    </svg>
    <div class="bento-art weather-art">
      <strong>{{ weather ? `${weather.temperature}°` : loading ? "…" : "—" }}</strong>
      <span>{{ weather ? `${weather.label} · 湿度 ${weather.humidity}%` : "天气与湿度" }}</span>
    </div>
    <div class="bento-copy">
      <h2>天气湿度</h2>
      <p>{{ city }} · 可改城市</p>
    </div>
    <form v-if="editing" class="weather-form" @submit.prevent="saveCity">
      <input v-model="draft" type="text" maxlength="32" placeholder="城市，例如上海" />
      <button class="btn btn-sage" type="submit">保存</button>
    </form>
    <button v-else class="bento-link" type="button" @click="editing = true">设置城市</button>
    <p v-if="error" class="bento-error">{{ error }}</p>
  </article>
</template>
