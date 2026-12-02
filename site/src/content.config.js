import { defineCollection } from "astro:content";
import { glob } from "astro/loaders";
import { z } from "astro/zod";

// Un chapitre = un fichier de ../content/chapters (hors README).
const chapters = defineCollection({
  loader: glob({ pattern: "[0-9]*.md", base: "../content/chapters" }),
  schema: z.object({
    order: z.number(),
    slug: z.string(),
    title: z.string(),
    robot: z.string(),
    period: z.string(),
    place: z.string(),
    links: z.array(z.object({ label: z.string(), url: z.string() })).default([]),
    draft: z.boolean().default(false),
  }),
});

export const collections = { chapters };
