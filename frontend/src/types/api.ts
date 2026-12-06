export type TaskId = 'ecommerce' | 'medical' | 'quantum';

export interface AnalysisResponse {
  task: TaskId;
  result: Record<string, unknown>;
  report_markdown: string;
  cached?: boolean;
}
