/** The matchbox labels on the website. Pictures: Amazon Berkeley Objects, CC BY 4.0. */

export interface Box {
  id: string;
  name: string;
  /** label colour, frame and ray colour, text colour */
  c: string;
  r: string;
  t?: string;
}

export const BOXES: Record<string, Box> = Object.fromEntries(
  (
    [
      ["backpack", "Blue backpack", "#f6b221", "#dd3b26"],
      ["backpack-back", "Blue backpack", "#f6b221", "#dd3b26"],
      ["headphones", "Headphones", "#2f86c9", "#f6b221", "#fff"],
      ["headphones-flat", "Headphones", "#2f86c9", "#f6b221", "#fff"],
      ["watch", "Wrist watch", "#2f7d52", "#f6b221", "#fff"],
      ["watch-front", "Wrist watch", "#2f7d52", "#f6b221", "#fff"],
      ["card-holder", "Card wallet", "#f4a6b0", "#4b2564"],
      ["wallet", "Red wallet", "#9fd0e6", "#233a85"],
      ["umbrella", "Navy umbrella", "#dd3b26", "#f6b221", "#fff"],
      ["bottle", "Water bottle", "#9fd0e6", "#233a85"],
      ["glasses", "Sunglasses", "#dd3b26", "#f6b221", "#fff"],
      ["power-bank", "Power bank", "#f6b221", "#4b2564"],
      ["mouse", "Purple mouse", "#f4a6b0", "#dd3b26"],
      ["notebook", "Black diary", "#2f86c9", "#fff3cf", "#fff"],
      ["cap", "Blue cap", "#f4a6b0", "#dd3b26"],
      ["pen", "Ink pen", "#2f7d52", "#fff3cf", "#fff"],
      ["planner", "Pineapple planner", "#4b2564", "#f6b221", "#fff"],
      ["earbuds", "Earbuds", "#f6b221", "#2f7d52"],
      ["red-backpack", "Red backpack", "#9fd0e6", "#4b2564"],
      ["handbag", "Yellow bag", "#233a85", "#f4a6b0", "#fff"],
      ["speaker", "Red speaker", "#f6b221", "#233a85"],
      ["orange-cap", "Orange cap", "#233a85", "#f6b221", "#fff"],
      ["green-umbrella", "Green umbrella", "#f4a6b0", "#4b2564"],
      ["black-backpack", "Black backpack", "#dd3b26", "#fff3cf", "#fff"],
      ["yellow-umbrella", "Yellow umbrella", "#4b2564", "#f4a6b0", "#fff"],
    ] as [string, string, string, string, string?][]
  ).map(([id, name, c, r, t]) => [id, { id, name, c, r, t }]),
);

const COLORS = ["#f6b221", "#9fd0e6", "#f4a6b0", "#2f86c9", "#2f7d52", "#dd3b26"];
/** A steady colour for a real report, from its id */
export const boxColor = (id: string) => COLORS[[...id].reduce((sum, ch) => sum + ch.charCodeAt(0), 0) % COLORS.length];
