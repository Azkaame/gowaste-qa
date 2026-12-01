# Manual Test Cases — GoWaste Mobile App

Run on a real device (Expo Go) against a local backend. Fill in **Actual** and **Status** while testing.
Status: Pass / Fail / Blocked / Not run. Log every Fail in `bug-reports/`.

| ID | Feature | Precondition | Steps | Expected | Actual | Status |
|---|---|---|---|---|---|---|
| MT-01 | Register | App installed | Open app → Register → fill valid data, role Masyarakat → Submit | Lands on home dashboard, name shown | | Not run |
| MT-02 | Register validation | — | Submit register form with password "123" | Inline error "Password minimal 6 karakter" | | Not run |
| MT-03 | Register validation | — | Password and confirm password differ | Inline error "Password tidak sama" | | Not run |
| MT-04 | Login | Registered user | Login with correct email/password | Home dashboard shown | | Not run |
| MT-05 | Login | Registered user | Login with wrong password | Error message, stays on login | | Not run |
| MT-06 | Choose location | Logged in, no location | Open "Pilih lokasi" → pick point → Save | Address saved, shown on profile | | Not run |
| MT-07 | Create deposit | Citizen, location set | New deposit → type Sisa Makanan, 2 kg, photo → Submit | Appears in history with status "Menunggu" | | Not run |
| MT-08 | Create deposit | Citizen | Submit with empty weight | Form blocks submit, shows error | | Not run |
| MT-09 | Photo upload | Citizen | Attach photo from gallery and camera | Photo preview shown, saved with deposit | | Not run |
| MT-10 | Breeder pending list | Breeder logged in, a deposit exists | Open pending tab | Citizen's new deposit is listed with address | | Not run |
| MT-11 | Accept | Breeder | Open deposit → Accept | Status becomes "Diterima", citizen sees update after refresh | | Not run |
| MT-12 | Complete | Accepted deposit | Breeder → Mark as done | Status "Selesai", weight added to both dashboards | | Not run |
| MT-13 | Reject | Pending deposit | Breeder → Reject with note | Status "Ditolak", note visible to citizen | | Not run |
| MT-14 | Articles | Logged in | Open Articles → open one | Full article text and image load | | Not run |
| MT-15 | Logout | Logged in | Profile → Logout → reopen app | Returns to login screen | | Not run |
| MT-16 | Offline | Logged in | Turn off internet → open history | Clear error message, no crash | | Not run |
| MT-17 | Session expiry | Logged in on device A | Login same account on device B → use device A | Device A asked to log in again | | Not run |
