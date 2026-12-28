type Vec = [number, number, number];

/** One stop of the journey: which statements it shows, and where the eye and the lamp stand. */
export type Stop = { id: StopId; claims: string[]; from: Vec; to: Vec; light: Vec };
export type StopId = "pour" | "man" | "words" | "child" | "basin" | "found" | "stone" | "pieces";

// Places are measured on the scan: its middle is 0,0,0 and it fits in a ball of radius 1. The front looks to +z.
export const STOPS: Stop[] = [
  { id: "pour", claims: [], from: [-2.03, 0.92, 3.19], to: [0, 0.02, 0], light: [-3, 2.5, 1.5] },
  { id: "man", claims: ["clm_djedhor_who", "clm_djedhor_falcons"], from: [0.64, 0.64, 1.37], to: [0, 0.38, -0.2], light: [-3, 1.5, 0.6] },
  { id: "words", claims: ["clm_je_purpose", "clm_je_cat"], from: [-1.76, 0.27, -0.2], to: [0, 0.14, -0.2], light: [-0.6, 3, 2.4] },
  { id: "child", claims: ["clm_je_stela"], from: [0.26, 0.33, 1.53], to: [0, 0.14, 0], light: [-3, 1.4, 0.7] },
  { id: "basin", claims: ["clm_je_use"], from: [0.7, 1.36, 1.71], to: [0, -0.16, 0.18], light: [-3, 1.2, -0.5] },
  { id: "found", claims: ["clm_je_found_on", "clm_je_found_at", "clm_je_found_how", "clm_je_spot_daressy", "clm_je_spot_newsletter", "clm_je_found_by"], from: [2.71, 0.12, 2.24], to: [0, 0, 0], light: [2, 1.2, 3] },
  { id: "stone", claims: ["clm_je_material_granite", "clm_je_material_granodiorite", "clm_je_material_basalt"], from: [2.35, 0.08, 0.84], to: [0, -0.22, 0], light: [0.8, 2.5, 2.4] },
  { id: "pieces", claims: ["clm_je_keeper", "clm_oim_keeper", "clm_cast_replica"], from: [-0.11, 0.83, 4.07], to: [0, 0, 0], light: [-2.5, 2, 2] },
];
