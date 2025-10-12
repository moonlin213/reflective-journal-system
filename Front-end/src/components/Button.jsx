import { chakra, Button} from '@chakra-ui/react'
import { useLocation } from 'react-router'

/* const NavButton = chakra(Button, {
    shouldForwardProp: (prop) => ["to", "variant"].includes(prop),
 })

export const MyButton = ({ to, ...props}) => {
    const location = useLocation();
    const isActive = location.pathname === to;
    const computedVariant = isActive ? "solid" : "ghost";
  return 
    <NavButton to={to} variant={computedVariant} {...props} />
} */

export const MyButton = (props) => {
    return <Button {...props} />
}