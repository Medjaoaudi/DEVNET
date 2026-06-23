import { Patient } from "./patient.model";

export interface RendezVous {
  _id?: string;
  patientId: string | Patient;
  doctorName: string;
  dateTime: string;
  reason: string;
  status?: "planifie" | "confirme" | "termine" | "annule";
}
