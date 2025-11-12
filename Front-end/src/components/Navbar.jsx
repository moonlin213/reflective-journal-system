import { ButtonGroup, Flex } from "@chakra-ui/react"
import { NavLink } from "react-router"
import { MyHeading } from "./heading"
import { MyButton } from "./Button"
import { Roles } from "../constants/Roles"
import { useAuth } from "../contexts/AuthContext"
import { getPathForRole } from "../utils/routeHelpers"

const linkMap = [
  { name: "Home", path: "/convenor", roles: [Roles.CONVENOR]  },
  { name: "Home", path: "/student", roles: [Roles.STUDENT]  },
  { name: "Home", path: "/supervisor", roles: [Roles.SUPERVISOR]  },
  { name: "Summary", path: "/summary", roles: [Roles.CONVENOR]  },
  { name: "User Management", path: "/user-management", roles: [Roles.CONVENOR] },
  { name: "Create", path: "/create", roles: [Roles.STUDENT]  },
];

export const Navbar = () => {
  const { role, token, logout } = useAuth()

  const filteredLinks = linkMap.filter(link => link.roles.length === 0 | link.roles.includes(role))

  return (
    <Flex as="nav" direction="row" width="100%" padding="1rem" position="absolute" top="0" left="0"
          bg="bg.emphasized" justifyContent="space-between" alignItems="center">
        <MyHeading as={NavLink} to={getPathForRole(role, token)}>
          Reflective Journal System
        </MyHeading>
        <ButtonGroup spacing={4}>
          {token && (
            filteredLinks.map((link) => (
                <NavLink to={link.path} >
                    {({ isActive }) => (
                        <MyButton variant={isActive ? "solid" : "ghost"}>
                            {link.name}
                        </MyButton>
                    )}
                </NavLink>
            )))}
            {token && (
              <MyButton as={NavLink} to="/" variant="outline" onClick={logout}>
                Logout
              </MyButton>
            )}
        </ButtonGroup>
    </Flex>
  )
}