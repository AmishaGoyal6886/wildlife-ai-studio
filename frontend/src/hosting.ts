/// <reference types="vite/client" />

export const savedExamplesAvailable = import.meta.env.VITE_SAVED_EXAMPLES === "1";
export const examplesOnly = savedExamplesAvailable && new URLSearchParams(location.search).get("examples") === "1";
export const demoPath = (file: string) => import.meta.env.BASE_URL + "demos/" + file;
