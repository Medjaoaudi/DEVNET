export interface Patient {
  _id?: string;
  firstName: string;
  lastName: string;
  birthDate: string;
  phone: string;
  email?: string;
  address?: string;
  photoUrl?: string;
}
