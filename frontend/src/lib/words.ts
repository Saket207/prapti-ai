import places from "@/data/campus_locations.json";

export const PLACES = places;

const SHORT: Record<string, string> = {
  block_1_heritage: "Heritage Block",
  block_2_library: "Central Library",
  blocks_3_4_aero_auto: "Automobile & Aeronautical",
  blocks_5_6_mechanical: "Mechanical Block",
  block_7_eee: "Electrical Block",
  blocks_8_9_10_biotech_chem: "Biotech & Chemistry",
  blocks_13_14_architecture: "Architecture Studios",
  blocks_16_17_mgmt_telecom: "MBA, MCA & Telecom",
  block_19_computing_hub: "Computing Hub",
  pc_sagar_auditorium: "Sagar Auditorium",
  central_dining_canteen: "Dining Hall & Canteens",
  indoor_gym_sports: "Gym & Indoor Sports",
  campus_gates_security: "Main Gates",
  parking_bays: "Parking",
};

export const placeName = (id: string) => SHORT[id] ?? id;

const TYPES: Record<string, string> = { id_card: "ID card", earphones: "Earphones", clothing: "Clothes" };
export const typeName = (category: string | null) =>
  category ? (TYPES[category] ?? category.replace(/_/g, " ").replace(/^./, (c) => c.toUpperCase())) : "Item";

/** "Blue bag", or "ID card" when there is no colour */
export function itemName(item: { category: string | null; color: string | null }) {
  const type = typeName(item.category);
  if (!item.color) return type;
  return `${item.color.replace(/^./, (c) => c.toUpperCase())} ${item.category === "id_card" ? type : type.toLowerCase()}`;
}

export const STATUS_TEXT = { lost: "Still looking", found: "Waiting for its owner", matched: "Owner found", returned: "Back home" } as const;

export const niceDate = (iso: string) =>
  new Intl.DateTimeFormat("en-IN", { day: "numeric", month: "short", hour: "numeric", minute: "2-digit" }).format(new Date(iso));

export const message = (error: unknown) => (error instanceof Error ? error.message : "Something went wrong. Please try again.");
