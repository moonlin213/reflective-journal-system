import { VStack, Text } from "@chakra-ui/react"
import { MyHeading } from "./heading"

export const WelcomeSession = ( {title, main, button} ) => {
    return (
        <VStack my="10vh" gap={8}>
            <MyHeading>{title}</MyHeading>
            <Text>{main}</Text>
            {button}
        </VStack>
    )
}