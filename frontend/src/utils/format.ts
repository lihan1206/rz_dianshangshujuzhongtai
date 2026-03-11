export function formatCurrency(value: number): string {
  return `¥ ${value.toLocaleString("zh-CN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
}

export function formatNumber(value: number): string {
  return value.toLocaleString("zh-CN");
}

export function platformLabel(platform: string): string {
  const map: Record<string, string> = {
    taobao: "淘宝",
    jd: "京东",
    pinduoduo: "拼多多",
    self: "自营",
    all: "全部平台"
  };
  return map[platform] ?? platform;
}

export function statusLabel(status: string): string {
  const map: Record<string, string> = {
    paid: "待发货",
    shipped: "运输中",
    delivered: "已完成",
    active: "运行中",
    paused: "已暂停"
  };
  return map[status] ?? status;
}
