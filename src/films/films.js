import { linux } from "./linux.js";
import { codes } from "./codes.js";
import { files } from "./files.js";
import { web } from "./web.js";
import { detective } from "./detective.js";
export const films = { ...linux, ...codes, ...files, ...web, ...detective };
