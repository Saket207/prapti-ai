/** Every call to the Prapti server. See docs/api.md. */

import { currentToken } from "./session";

export const API_URL = (process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000").replace(/\/$/, "");

export type Kind = "lost" | "found";
export type Status = "lost" | "found" | "matched" | "returned";

export interface Item {
  id: string;
  kind: Kind;
  status: Status;
  description: string | null;
  category: string | null;
  color: string | null;
  location_id: string;
  event_time: string;
  blurred_image_url: string | null;
  created_at: string;
}

export interface Match {
  found_item: Item;
  score: number;
  strong: boolean;
  breakdown: { visual: number; text: number; location: number; time: number };
}

export interface Claim {
  id: string;
  lost_item_id: string;
  found_item_id: string;
  verified: boolean;
  returned: boolean;
  qr_token: string | null;
}

export interface Stats {
  by_status: Record<Status, number>;
  by_location: { location_id: string; lost: number; found: number }[];
  by_category: { category: string; count: number }[];
  return_rate: number;
}

async function call<T>(path: string, options: { json?: object; form?: FormData } = {}): Promise<T> {
  const token = await currentToken();
  const headers: Record<string, string> = {};
  if (token) headers.Authorization = `Bearer ${token}`;
  if (options.json) headers["Content-Type"] = "application/json";
  const body = options.form ?? (options.json ? JSON.stringify(options.json) : undefined);

  let answer: Response;
  try {
    answer = await fetch(API_URL + path, { method: body ? "POST" : "GET", headers, body });
  } catch {
    throw new Error("We can't reach the Prapti server. Please check your internet and try again in a minute.");
  }
  const data = await answer.json().catch(() => null);
  if (!answer.ok) throw new Error(data?.detail || "Something went wrong. Please try again.");
  return data as T;
}

export const api = {
  reportLost: (form: FormData) => call<{ item: Item; matches: Match[] }>("/items/lost", { form }),
  reportFound: (form: FormData) => call<Item>("/items/found", { form }),
  myItems: () => call<Item[]>("/items/mine"),
  myClaims: () => call<{ claims: Claim[] }>("/claims/mine").then((d) => d.claims),
  matches: (lostId: string) => call<{ matches: Match[] }>(`/matches/${lostId}`).then((d) => d.matches),
  startClaim: (lostId: string, foundId: string) =>
    call<{ claim_id: string; question: string; attempts_left: number }>("/claims", { json: { lost_item_id: lostId, found_item_id: foundId } }),
  answer: (claimId: string, answer: string) =>
    call<{ verified: boolean; qr_token: string | null; attempts_left: number | null }>(`/claims/${claimId}/verify`, { json: { answer } }),
  confirmHandover: (code: string) => call<{ status: Status; category: string | null }>("/handover/confirm", { json: { qr_token: code } }),
  stats: () => call<Stats>("/admin/stats"),
  allItems: (filter: string) => call<Item[]>(`/admin/items${filter}`),
  changeStatus: (id: string, status: Status) => call<Item>(`/admin/items/${id}/status`, { json: { status, note: "Changed by the campus desk" } }),
  originalPhoto: (id: string) => call<{ original_image_url: string }>(`/admin/original/${id}`).then((d) => d.original_image_url),
};
