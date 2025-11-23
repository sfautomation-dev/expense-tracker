import { z } from 'zod'

export const fileSchema = z.object({
  file: z.instanceof(File).refine(
    file => file.size <= 50 * 1024 * 1024,
    'File size must be less than 50MB'
  ).refine(
    file => file.name.endsWith('.csv'),
    'File must be a CSV'
  ),
})

export const overrideCategorySchema = z.object({
  category: z.string().min(1, 'Category is required'),
  note: z.string().optional(),
})

export const transactionFilterSchema = z.object({
  skip: z.number().int().nonnegative().default(0),
  limit: z.number().int().positive().default(50),
  category: z.string().optional(),
  date_from: z.string().optional(),
  date_to: z.string().optional(),
  min_amount: z.number().optional(),
  max_amount: z.number().optional(),
  status: z.string().optional(),
})
