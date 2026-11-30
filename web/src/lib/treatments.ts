export const TREATMENT_ROLES = ["introduces", "formalizes", "applies", "reviews", "assumes"] as const;
export type TreatmentRole = (typeof TREATMENT_ROLES)[number];
