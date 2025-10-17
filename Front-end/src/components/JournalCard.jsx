import { Card } from "@chakra-ui/react"
import { MyButton } from "./Button"

export const JournalCard = ({number}) => {
    return (
        <Card.Root width="320px" variant="elevated">
            <Card.Body gap="2">
                <Card.Title mt="2">Journal {number}</Card.Title>
                    <Card.Description>
                    This is a brief description of the journal entry.
                    </Card.Description>
            </Card.Body>
      <Card.Footer justifyContent="flex-start" gap="2">
        <MyButton variant="solid" colorPalette="gray.950">View Details</MyButton>
        <MyButton variant="subtle" colorPalette="gray.950">View Feedback</MyButton>
      </Card.Footer>
    </Card.Root>
  )
}