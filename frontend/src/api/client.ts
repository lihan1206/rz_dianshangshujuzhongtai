import axios from "axios";
import { message } from "antd";

import { clearAuth, getToken } from "../utils/auth";

const client = axios.create({
  baseURL: "/",
  timeout: 12000
});

client.interceptors.request.use((config) => {
  const token = getToken();
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

client.interceptors.response.use(
  (response) => response,
  (error) => {
    const status = error.response?.status;
    const messageText = error.response?.data?.message ?? "请求失败，请稍后重试";

    if (status === 401) {
      clearAuth();
      if (!window.location.pathname.includes("/login")) {
        message.error("登录状态已过期，请重新登录");
        window.location.href = "/login";
      }
    } else {
      message.error(messageText);
    }

    return Promise.reject(error);
  }
);

export default client;
