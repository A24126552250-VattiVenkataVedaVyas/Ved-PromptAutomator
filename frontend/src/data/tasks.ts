import { Atom, HeartPulse, ShoppingBag } from 'lucide-react';
import type { LucideIcon } from 'lucide-react';
import type { TaskId } from '../types/api';

export interface TaskDefinition {
  id: TaskId;
  title: string;
  subtitle: string;
  description: string;
  icon: LucideIcon;
  accent: 'cyan' | 'violet' | 'blue';
  prompt: string;
}

export const TASKS: readonly TaskDefinition[] = [
  {
    id: 'ecommerce',
    title: 'CommerceGuard',
    subtitle: 'MEDIUM CRITICALITY',
    description: 'Evaluate practical e-commerce automation, operational risks and human approval controls.',
    icon: ShoppingBag,
    accent: 'cyan',
    prompt: 'Is it possible to automate medium-criticality e-commerce tasks using AI? What are the risks and how can they be mitigated?',
  },
  {
    id: 'medical',
    title: 'MedGuard',
    subtitle: 'HIGH CRITICALITY',
    description: 'Assess the benefits, limitations and safety boundaries of AI in healthcare.',
    icon: HeartPulse,
    accent: 'violet',
    prompt: 'Is it possible and safe to automate high-criticality tasks in the medical domain? Provide five pros and cons, risks and mitigation strategies.',
  },
  {
    id: 'quantum',
    title: 'QuantumLens',
    subtitle: 'AI × QUANTUM COMPUTING',
    description: 'Compare classical AI and quantum computing across low, medium and high criticality.',
    icon: Atom,
    accent: 'blue',
    prompt: 'Is it possible to automate low-, medium- and high-criticality tasks using quantum computing? Compare AI technology with quantum computing.',
  },
];

export function findTask(id: TaskId): TaskDefinition {
  return TASKS.find(task => task.id === id) ?? TASKS[0];
}
