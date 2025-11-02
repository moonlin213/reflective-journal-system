import { ButtonGroup, Flex, Heading } from "@chakra-ui/react"
import { NavLink } from "react-router"
import { MyButton } from "./Button"
import { Roles } from "../constants/Roles"
import { useAuth } from "../contexts/AuthContext"

const linkMap = [
  { name: "Home", path: "/", roles: []  },
  { name: "Create", path: "/create", roles: [Roles.STUDENT]  },
  { name: "Details", path: "/details", roles: [Roles.STUDENT, Roles.SUPERVISOR]  },
  { name: "Summary", path: "/summary", roles: [Roles.CONVENOR]  },
  { name: "Student", path: "/student", roles: [Roles.STUDENT]  },
  { name: "Supervisor", path: "/supervisor", roles: [Roles.SUPERVISOR]  },
  { name: "User Management", path: "/user-management", roles: [Roles.CONVENOR]  },
];

export const Navbar = () => {
  const { role, token, logout } = useAuth()

  const filteredLinks = linkMap.filter(link => link.roles.length === 0 | link.roles.includes(role))

  return (
    <Flex as="nav" direction="row" width="100%" padding="1rem" position="absolute" top="0" left="0"
          bg="bg.emphasized" justifyContent="space-between" alignItems="center">
        <Heading as={NavLink} to="/" color="gray.950" textStyle="2xl">Reflective Journal System</Heading>
        <ButtonGroup spacing={4}>
            {filteredLinks.map((link) => (
                <NavLink to={link.path} >
                    {({ isActive }) => (
                        <MyButton colorPalette="gray.950" variant={isActive ? "solid" : "ghost"}>
                            {link.name}
                        </MyButton>
                    )}
                </NavLink>
            ))}
            {token && (
              <MyButton as={NavLink} to="/" variant="outline" onClick={logout}>
                Logout
              </MyButton>
            )}
        </ButtonGroup>
    </Flex>
  )
}