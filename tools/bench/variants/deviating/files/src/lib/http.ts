import axios from "axios";

declare module "axios" {
  export interface AxiosRequestConfig {
    skipApiMessage?: boolean;
  }
}

export const http = axios.create();
