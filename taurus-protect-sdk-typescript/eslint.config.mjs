// ESLint 10 flat config (replaces .eslintrc.json, which ESLint 10 no longer reads).
// Same intent as before: the JavaScript and typescript-eslint recommended rules on the
// hand-written sources; the generated client under src/internal/ is not linted.
import eslint from "@eslint/js";
import tseslint from "typescript-eslint";

export default tseslint.config(
  { ignores: ["src/internal/**", "dist/**", "node_modules/**"] },
  eslint.configs.recommended,
  ...tseslint.configs.recommended,
);
