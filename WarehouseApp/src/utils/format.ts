export const pad2 = (n: number) => String(n).padStart(2, '0');

/** 15.01 14:30 —— 原型图中的时间格式 */
export function formatDateTime(ts: number): string {
  const d = new Date(ts);
  return `${pad2(d.getDate())}.${pad2(d.getMonth() + 1)} ${pad2(d.getHours())}:${pad2(
    d.getMinutes(),
  )}`;
}

export function formatDate(ts: number): string {
  const d = new Date(ts);
  return `${pad2(d.getDate())}.${pad2(d.getMonth() + 1)}.${d.getFullYear()}`;
}

export function formatQty(qty: number, unit: string): string {
  return `${qty} ${unit}`;
}

export function formatMoney(value: number): string {
  return `${value} руб.`;
}

/** 「5 шт」/「5 件」—— 用于双语标签 */
export function qtyBi(qty: number, unit: string, unitZh: string): string {
  return `${qty} ${unit} / ${qty} ${unitZh}`;
}

export const unitZh = (unit: string): string => {
  switch (unit) {
    case 'кг':
      return '千克';
    case 'л':
      return '升';
    case 'уп':
      return '包';
    default:
      return '件';
  }
};
