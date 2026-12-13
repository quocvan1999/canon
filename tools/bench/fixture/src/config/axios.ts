import axios from "axios";

declare module "axios" {
  export interface AxiosRequestConfig {
    skipApiMessage?: boolean;
  }
}

export const customAxios = axios.create();
