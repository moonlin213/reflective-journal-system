import { Roles } from "../constants/Roles"

export const getPathForRole = (role, token) => {
    if (!token) return "/"
    switch (role) {
    case Roles.STUDENT:
      return "/student"
    case Roles.SUPERVISOR:
      return "/supervisor"
    case Roles.CONVENOR:
      return "/convenor"
    default:
      return "/"
  }
}