export interface Env {
  name: string;
  label: string;
  description?: string;
  default?: string;
  preset?: boolean;
  select?: { text: string; value: string; default?: boolean }[];
}

/** One entry in a Portainer v3 templates.json */
export interface Template {
  type: 1 | 3;
  title: string;
  name: string;
  description: string;
  categories: string[];
  platform: string;
  logo: string;
  note: string;
  restart_policy: string;
  image?: string;
  ports?: string[];
  volumes?: { container: string }[];
  env?: Env[];
  repository?: { url: string; stackfile: string };
}

export interface Card {
  slug: string;
  title: string;
  blurb: string;
  logo: string;
  categories: string[];
}

export interface App extends Card {
  source: string;
  note: string;
  inMainList: boolean;
  template: Template;
}

export interface Service {
  name: string;
  image?: string;
  ports: string[];
  volumes: string[];
}

export interface Stack {
  compose: string;
  services: Service[];
  images: string[];
  volumes: string[];
}

export type Lang = 'yaml' | 'shell' | 'env' | 'text';

export interface Tab {
  id: string;
  label: string;
  lang: Lang;
  code: string;
  intro: string;
  note?: string;
  steps?: string[];
}
