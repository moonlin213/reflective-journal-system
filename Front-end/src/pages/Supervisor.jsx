import {
	Heading,
	Text,
	Stack,
	StackSeparator,
	VStack,
	SimpleGrid,
} from '@chakra-ui/react'
import { PageLayout } from '../themes/PageLayout'
import { MyButton } from '../components/Button'
import { StudentCard } from '../components/StudentCard'
import { WelcomeSession } from '../components/WelcomeSession'

const cards = []

for (let i = 1; i <= 6; i++) {
	cards.push(<StudentCard number={i} />)
}

export default function Supervisor() {
	return (
		<PageLayout>
			<Stack separator={<StackSeparator />}>
				<WelcomeSession
					title="Welcome Back!"
					main="You can give feedback on students' Journals here."
					button={<MyButton size="2xl">Search Student</MyButton>}
				/>
				<SimpleGrid columns={3} columnGap="2" rowGap="4" my="5vh">
					{cards}
				</SimpleGrid>
			</Stack>
		</PageLayout>
	)
}
