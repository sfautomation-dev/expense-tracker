export const transactionShape = {
  id: 0,
  user_id: '',
  txn_date: '',
  amount: 0,
  currency: 'USD',
  merchant: '',
  description: '',
  category: null,
  category_confidence: null,
  category_source: null,
  status: 'processed',
  created_at: '',
  updated_at: '',
  raw_json: {},
}

export const uploadJobShape = {
  id: '',
  filename: '',
  status: 'pending',
  records_processed: 0,
  records_failed: 0,
  error_message: null,
  created_at: '',
  started_at: null,
  completed_at: null,
}

export const categoryShape = {
  id: 0,
  name: '',
  description: '',
}

export const overrideShape = {
  id: '',
  transaction_id: 0,
  old_category: null,
  new_category: '',
  note: null,
  created_at: '',
}
